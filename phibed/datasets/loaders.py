# -*- coding: utf-8 -*-
"""
phibed/datasets/loaders.py — the DATASET LOADERS.

Each loader reads its dataset's files into a ``Dataset``: the declared sample
count + the per-sample metadata + a lazy reader for the raw signal. The
loaders NEVER invent a sample: a missing file is a raised absence (Law 171),
and the count is read from the data (the registry's declared count is VERIFIED
by the test, never assumed).

 load_brugada_huca  the WFDB.dat/.hea (wfdb 4.3.1)
 load_mitdb   the WFDB (the canonical 48 records)
 load_sph_mini   the HDF5.h5 (h5py)
 load_cachet_cadb_mini the Unisens.bin + unisens.xml (the manual reader)
 load_genome_fasta  the FASTA.fa.gz (the manual reader)
 load_clinvar_vcf  the VCF.vcf.gz (the manual reader; 4.6M variants)
 load_viral_genomes the FASTA.fna.gz (the manual reader; 19,625 seqs)
 load_fracatlas  the JPG X-rays (the PIL)

The honesty: a sample's ``signal`` is the file's OWN bytes (the wfdb's
``p_signal`` / the h5's ``ecg`` / the.bin's int16 / the FASTA's sequence /
the VCF's REF allele / the JPG's pixels) — never a synthesized waveform. The
loaders carry the dataset's metadata (the CSV rows / the XML attributes / the
FASTA headers / the VCF INFO) verbatim. The floor is never zero (Law 171):
every channel reads a floor, never a null.

The caching: the parsed sample METADATA is cached to disk (a JSON file keyed
by the source files' size+mtime) so the verify commands do not re-parse the
943 MB on every run; the raw signals are ALWAYS read from the files (never
cached — the cache is a metadata index, not a data copy). The ClinVar VCF
(4.6M variants) is streamed, never materialized.
"""
from __future__ import annotations

import gzip
import hashlib
import json
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Iterator

import numpy as np

try: # a truncated X-ray is read as far as its bytes go (never a synthesized fill)
 from PIL import ImageFile
 ImageFile.LOAD_TRUNCATED_IMAGES = True
except Exception: # pragma: no cover
 pass

from phibed.datasets.registry import DATASETS, get_dataset

#: The cache dir (the parsed sample metadata; the signals are never cached).
_CACHE_DIR = Path(__file__).resolve().parent / "cache"

#: The in-memory cache (one Dataset per process — the loaders are read-only).
_MEM_CACHE: dict[str, "Dataset"] = {}

#: The standard 12-lead names (the SPH h5 carries no channel names; the order
#: is the dataset's declared 12-lead order [DECLARED]).
LEAD_NAMES_12 = ("I", "II", "III", "aVR", "aVL", "aVF",
     "V1", "V2", "V3", "V4", "V5", "V6")


# ---------------------------------------------------------------------------
# The Sample + the Dataset
# ---------------------------------------------------------------------------

@dataclass
class Sample:
 """One dataset sample: its identity + its file's own metadata.

 ``offset``/``length`` are the byte offset/length of the sample's record
 inside a shared file (the FASTA / the VCF) — the lazy readers seek to it.
 """

 id: str
 index: int
 path: Path | None
 fs: float | None
 n_samples: int
 n_channels: int
 channels: tuple[str, ...]
 metadata: dict
 offset: int | None = None
 length: int | None = None


class LazySamples:
 """A read-only sequence of Sample objects, materialized on access.

 The ClinVar VCF carries 4,620,536 variants — materializing them as Sample
 objects would be ~1 GB. The sequence stores only the count + a getter +
 a streaming iterator; the samples are read from the file on access.
 """

 def __init__(self, count: int, getter: Callable[[int], Sample],
     iterator: Callable[[], Iterator[Sample]]):
  self._count = int(count)
  self._getter = getter
  self._iterator = iterator

 def __len__(self) -> int:
  return self._count

 def __getitem__(self, index):
  if isinstance(index, slice):
   return [self._getter(i)
     for i in range(*index.indices(self._count))]
  if index < 0:
   index += self._count
  if not (0 <= index < self._count):
   raise IndexError(f"the sample index {index} is outside "
        f"0..{self._count - 1}")
  return self._getter(index)

 def __iter__(self) -> Iterator[Sample]:
  return self._iterator()


class Dataset:
 """A loaded dataset: the samples + the metadata + the lazy signal reader."""

 def __init__(self, key: str, category: str, format: str, samples,
     metadata: dict, reader: Callable[[Sample], object],
     iterator: Callable[[], Iterator[Sample]] | None = None,
     signal_iterator: Callable[[], Iterator[object]] | None = None):
  self.key = key
  self.category = category
  self.format = format
  self.samples = samples
  self.metadata = metadata
  self._reader = reader
  self._iterator = iterator or (lambda: iter(samples))
  self._signal_iterator = signal_iterator

 @property
 def count(self) -> int:
  return len(self.samples)

 def get_signal(self, index: int):
  """The sample's raw signal, read from its file (never cached)."""
  return self._reader(self.samples[index])

 def iter_samples(self) -> Iterator[Sample]:
  """Iterate the samples (streaming for the lazy datasets)."""
  return self._iterator()

 def iter_sample_signals(self) -> Iterator[tuple[Sample, object]]:
  """Iterate ``(sample, signal)`` PAIRS.

  The FASTA datasets (the genome / the viral) stream the sequences in
  one pass — a random seek into a gzip stream would be O(n²). The
  other datasets read each sample's signal from its own file.
  """
  if self._signal_iterator is not None:
   for sample, signal in zip(self.samples, self._signal_iterator()):
    yield sample, signal
  else:
   for sample in self._iterator():
    yield sample, self._reader(sample)

 def __repr__(self) -> str: # pragma: no cover
  return (f"Dataset(key={self.key!r}, category={self.category!r}, "
    f"format={self.format!r}, count={self.count})")


# ---------------------------------------------------------------------------
# The shared helpers (the cache + the parsing)
# ---------------------------------------------------------------------------

def _jsonable(value):
 """Convert a pandas/numpy scalar to a JSON-safe value."""
 if hasattr(value, "item"):
  try:
   return value.item()
  except (ValueError, AttributeError):
   pass
 if isinstance(value, Path):
  return str(value)
 return value


def _source_stamp(sources) -> str:
 """A stamp of the source files' paths + sizes + mtimes (the cache key)."""
 h = hashlib.sha256()
 for src in sources:
  p = Path(src)
  if p.is_dir():
   for child in sorted(p.rglob("*")):
    if child.is_file():
     st = child.stat()
     h.update(f"{child}|{st.st_size}|{st.st_mtime_ns}\n"
       .encode("utf-8", "replace"))
  elif p.is_file():
   st = p.stat()
   h.update(f"{p}|{st.st_size}|{st.st_mtime_ns}\n".encode("utf-8"))
 return h.hexdigest()[:16]


def _sample_to_doc(s: Sample) -> dict:
 return {
  "id": s.id, "index": s.index, "path": str(s.path) if s.path else None,
  "fs": s.fs, "n_samples": s.n_samples, "n_channels": s.n_channels,
  "channels": list(s.channels),
  "metadata": {k: _jsonable(v) for k, v in s.metadata.items()},
  "offset": s.offset, "length": s.length,
 }


def _sample_from_doc(d: dict) -> Sample:
 return Sample(
  id=d["id"], index=int(d["index"]),
  path=Path(d["path"]) if d.get("path") else None,
  fs=d.get("fs"), n_samples=int(d["n_samples"]),
  n_channels=int(d["n_channels"]),
  channels=tuple(d.get("channels", ())),
  metadata=dict(d.get("metadata", {})),
  offset=d.get("offset"), length=d.get("length"),
 )


def _dataset_to_doc(ds: Dataset) -> dict:
 samples = [_sample_to_doc(s) for s in ds.samples]
 return {
  "key": ds.key, "category": ds.category, "format": ds.format,
  "samples": samples,
  "metadata": {k: _jsonable(v) for k, v in ds.metadata.items()},
 }


def _signal_iterator_for(key: str, samples) -> Callable | None:
 """The streaming signal iterator for the FASTA datasets (re-attached on
 the cache path — a random gzip seek would be O(n²))."""
 if key == "genome_grch38":
  files: list[Path] = []
  for s in samples:
   if s.path is not None and s.path not in files:
    files.append(s.path)
  return lambda: (seq for f in files for seq in _iter_fasta_signals(f))
 if key == "viral_genomes" and samples:
  path = samples[0].path
  return lambda: _iter_fasta_signals(path)
 return None


def _dataset_from_doc(doc: dict, reader: Callable[[Sample], object],
      iterator: Callable[[], Iterator[Sample]] | None
      ) -> Dataset:
 samples = [_sample_from_doc(d) for d in doc["samples"]]
 return Dataset(key=doc["key"], category=doc["category"],
     format=doc["format"], samples=samples,
     metadata=dict(doc.get("metadata", {})),
     reader=reader, iterator=iterator,
     signal_iterator=_signal_iterator_for(doc["key"], samples))


def _cached(key: str, sources, builder: Callable[[], Dataset],
   cacheable: bool = True) -> Dataset:
 """The in-memory + on-disk cache for a loader's parsed metadata.

 The signals are NEVER cached — only the sample metadata (the index). The
 cache key is the source files' size+mtime stamp; a changed dataset
 invalidates it.
 """
 if key in _MEM_CACHE:
  return _MEM_CACHE[key]
 stamp = _source_stamp(sources)
 cache_file = _CACHE_DIR / f"{key}-{stamp}.json"
 if cacheable and cache_file.exists():
  doc = json.loads(cache_file.read_text(encoding="utf-8"))
  ds = _dataset_from_doc(doc, _READERS[key], _ITERATORS.get(key))
 else:
  ds = builder()
  if cacheable:
   _CACHE_DIR.mkdir(parents=True, exist_ok=True)
   cache_file.write_text(
    json.dumps(_dataset_to_doc(ds), ensure_ascii=False),
    encoding="utf-8")
 _MEM_CACHE[key] = ds
 return ds


# ---------------------------------------------------------------------------
# The signal readers (the file's OWN bytes)
# ---------------------------------------------------------------------------

def _read_wfdb(sample: Sample):
 import wfdb
 p = str(sample.path)
 if p.endswith(".hea"):
  p = p[:-4]   # wfdb appends '.hea' itself
 return wfdb.rdrecord(p).p_signal


def _read_hdf5(sample: Sample):
 import h5py
 with h5py.File(sample.path, "r") as f:
  return f["ecg"][:]


def _read_unisens(sample: Sample):
 return np.fromfile(sample.path, dtype="<i2")


def _read_fasta(sample: Sample) -> str:
 """The sequence from a (gzipped) FASTA at the sample's byte range."""
 opener = gzip.open if str(sample.path).endswith(".gz") else open
 with opener(sample.path, "rb") as fh:
  fh.seek(int(sample.offset))
  raw = fh.read(int(sample.length))
 return raw.decode("ascii", "replace").replace("\n", "").strip()


def _read_vcf(sample: Sample) -> str:
 """The variant's REF allele from the (gzipped) VCF at the byte range."""
 opener = gzip.open if str(sample.path).endswith(".gz") else open
 with opener(sample.path, "rb") as fh:
  fh.seek(int(sample.offset))
  raw = fh.read(int(sample.length))
 fields = raw.decode("utf-8", "replace").rstrip("\n").split("\t")
 return fields[3] if len(fields) > 3 else ""


def _read_jpg(sample: Sample):
 from PIL import Image, ImageFile
 # a truncated X-ray is read as far as its bytes go (the honest read: the
 # file's own pixels, never a synthesized fill)
 ImageFile.LOAD_TRUNCATED_IMAGES = True
 with Image.open(sample.path) as img:
  return np.array(img)


_READERS: dict[str, Callable[[Sample], object]] = {
 "brugada_huca": _read_wfdb,
 "mitdb": _read_wfdb,
 "sph_mini": _read_hdf5,
 "cachet_cadb_mini": _read_unisens,
 "genome_grch38": _read_fasta,
 "clinvar": _read_vcf,
 "viral_genomes": _read_fasta,
 "fracatlas": _read_jpg,
}

#: The streaming iterators for the lazy datasets (the ClinVar VCF).
_ITERATORS: dict[str, Callable[[], Iterator[Sample]]] = {}


# ---------------------------------------------------------------------------
# The manual parsers (the FASTA / the VCF / the Unisens XML)
# ---------------------------------------------------------------------------

def _parse_fasta(path: Path):
 """Yield ``(header, offset, length, n_bases)`` per FASTA record.

 The offsets are in the DECOMPRESSED stream (the reader seeks in it).
 """
 opener = gzip.open if str(path).endswith(".gz") else open
 with opener(path, "rb") as fh:
  offset = 0
  header = None
  seq_offset = 0
  seq_len = 0
  n_bases = 0
  for line in fh:
   if line.startswith(b">"):
    if header is not None:
     yield header, seq_offset, seq_len, n_bases
    header = line[1:].decode("utf-8", "replace").strip()
    seq_offset = offset + len(line)
    seq_len = 0
    n_bases = 0
   else:
    seq_len += len(line)
    n_bases += len(line.strip())
   offset += len(line)
  if header is not None:
   yield header, seq_offset, seq_len, n_bases


def _parse_vcf_lines(path: Path):
 """Yield ``(offset, length, fields)`` per VCF variant line (streaming)."""
 opener = gzip.open if str(path).endswith(".gz") else open
 with opener(path, "rb") as fh:
  offset = 0
  for line in fh:
   if not line.startswith(b"#"):
    yield (offset, len(line),
      line.decode("utf-8", "replace").rstrip("\n").split("\t"))
   offset += len(line)


def _iter_fasta_signals(path: Path) -> Iterator[str]:
 """Stream the FASTA's sequences in one pass (the offsets are not seeked)."""
 opener = gzip.open if str(path).endswith(".gz") else open
 chunks: list[bytes] = []
 with opener(path, "rb") as fh:
  for line in fh:
   if line.startswith(b">"):
    if chunks:
     yield (b"".join(chunks).decode("ascii", "replace")
      .replace("\n", "").strip())
     chunks = []
   else:
    chunks.append(line)
  if chunks:
   yield (b"".join(chunks).decode("ascii", "replace")
    .replace("\n", "").strip())


def _parse_unisens_xml(path: Path) -> dict:
 """The Unisens XML's ecg signalEntry + the custom attributes."""
 root = ET.parse(path).getroot()
 entry = None
 for se in root.findall("signalEntry"):
  if se.get("contentClass") == "ecg":
   entry = se
   break
 if entry is None:
  raise ValueError(f"the Unisens file {path} carries no ecg signalEntry")
 attrs = {ca.get("key"): ca.get("value")
    for ca in root.findall("customAttributes/customAttribute")}
 return {
  "entry": entry,
  "attrs": attrs,
  "channels": tuple(ch.get("name") for ch in entry.findall("channel")),
  "sample_rate": float(entry.get("sampleRate")),
  "data_type": entry.get("dataType"),
  "unit": entry.get("unit"),
  "bin_id": entry.get("id"),
  "duration": root.get("duration"),
  "measurement_id": root.get("measurementId"),
  "timestamp_start": root.get("timestampStart"),
 }


# ---------------------------------------------------------------------------
# The loaders
# ---------------------------------------------------------------------------

def _build_brugada_huca() -> Dataset:
 e = get_dataset("brugada_huca")
 root = Path(e["path"])
 import pandas as pd
 import wfdb
 meta = pd.read_csv(root / "metadata.csv")
 samples: list[Sample] = []
 for i, row in meta.iterrows():
  pid = str(int(row["patient_id"]))
  hea = root / "files" / pid / f"{pid}.hea"
  if not hea.exists():
   raise FileNotFoundError(
    f"the Brugada record {pid} has no header ({hea}) — absent is "
    f"spoken (Law 171)")
  h = wfdb.rdheader(str(hea)[:-4])
  samples.append(Sample(
   id=pid, index=i, path=hea, fs=float(h.fs),
   n_samples=int(h.sig_len), n_channels=int(h.n_sig),
   channels=tuple(h.sig_name),
   metadata={k: _jsonable(v) for k, v in row.items()}))
 cohorts = {"healthy_control": int((meta["brugada"] == 0).sum()),
    "brugada": int((meta["brugada"] > 0).sum())}
 return Dataset(key="brugada_huca", category=e["category"],
     format=e["format"], samples=samples,
     metadata={"source": e["source"], "license": e["license"],
        "cohorts": cohorts, "root": str(root)},
     reader=_READERS["brugada_huca"])


def load_brugada_huca() -> Dataset:
 """The Brugada-UCA WFDB: 363 12-lead ECGs (76 Brugada + 287 healthy)."""
 e = get_dataset("brugada_huca")
 root = Path(e["path"])
 sources = [root / "metadata.csv"] + sorted(root.glob("files/*/*.hea"))
 return _cached("brugada_huca", sources, _build_brugada_huca)


def _build_mitdb() -> Dataset:
 e = get_dataset("mitdb")
 root = Path(e["path"])
 import wfdb
 hea_files = sorted(root.glob("*.hea"))
 # the canonical 48 records live in the top dir; the extended x_mitdb (23)
 # is a subdirectory and is NOT counted.
 samples: list[Sample] = []
 for i, hea in enumerate(hea_files):
  h = wfdb.rdheader(str(hea)[:-4])
  samples.append(Sample(
   id=hea.stem, index=i, path=hea, fs=float(h.fs),
   n_samples=int(h.sig_len), n_channels=int(h.n_sig),
   channels=tuple(h.sig_name), metadata={}))
 return Dataset(key="mitdb", category=e["category"], format=e["format"],
     samples=samples,
     metadata={"source": e["source"], "license": e["license"],
        "cohorts": {"arrhythmia": len(samples)},
        "root": str(root),
        "n_extended_excluded": 23},
     reader=_READERS["mitdb"])


def load_mitdb() -> Dataset:
 """The MIT-BIH WFDB: the canonical 48 arrhythmia records."""
 e = get_dataset("mitdb")
 root = Path(e["path"])
 sources = sorted(root.glob("*.hea"))
 return _cached("mitdb", sources, _build_mitdb)


def _build_sph_mini() -> Dataset:
 e = get_dataset("sph_mini")
 root = Path(e["path"])
 import h5py
 import pandas as pd
 meta = pd.read_csv(root / "metadata.csv")
 code = pd.read_csv(root / "code.csv")
 code_by_num = {str(row["Code"]): row for _, row in code.iterrows()}
 meta_by_id = {row["ECG_ID"]: row for _, row in meta.iterrows()}
 records = sorted((root / "records").glob("*.h5"))
 samples: list[Sample] = []
 for i, rec in enumerate(records):
  ecg_id = rec.stem
  row = meta_by_id.get(ecg_id)
  if row is None:
   raise ValueError(
    f"the SPH record {ecg_id} is not in metadata.csv — absent is "
    f"spoken (Law 171)")
  with h5py.File(rec, "r") as f:
   shape = tuple(f["ecg"].shape)
   dtype = str(f["ecg"].dtype)
  aha = str(row["AHA_Code"])
  desc = ""
  for num in aha.split(";"):
   hit = code_by_num.get(num.strip())
   if hit is not None:
    desc = str(hit["Description"])
    break
  samples.append(Sample(
   id=ecg_id, index=i, path=rec, fs=500.0,
   n_samples=int(shape[1]), n_channels=int(shape[0]),
   channels=LEAD_NAMES_12,
   metadata={"AHA_Code": aha, "description": desc,
      "Patient_ID": str(row["Patient_ID"]),
      "Age": _jsonable(row["Age"]), "Sex": str(row["Sex"]),
      "N": _jsonable(row["N"]), "dtype": dtype,
      "healthy_control": aha.strip() == "1"}))
 cohorts = {"healthy_control": int(sum(s.metadata["healthy_control"]
           for s in samples)),
    "arrhythmia": int(sum(not s.metadata["healthy_control"]
          for s in samples))}
 return Dataset(key="sph_mini", category=e["category"], format=e["format"],
     samples=samples,
     metadata={"source": e["source"], "license": e["license"],
        "cohorts": cohorts, "root": str(root),
        "n_metadata_rows": int(len(meta))},
     reader=_READERS["sph_mini"])


def load_sph_mini() -> Dataset:
 """The SPH-Mini HDF5: 100 12-lead ECGs (500 Hz, 10 s)."""
 e = get_dataset("sph_mini")
 root = Path(e["path"])
 sources = [root / "metadata.csv", root / "code.csv"] + \
  sorted((root / "records").glob("*.h5"))
 return _cached("sph_mini", sources, _build_sph_mini)


def _build_cachet_cadb_mini() -> Dataset:
 e = get_dataset("cachet_cadb_mini")
 root = Path(e["path"])
 xmls = sorted(root.rglob("unisens.xml"))
 samples: list[Sample] = []
 for i, xml in enumerate(xmls):
  info = _parse_unisens_xml(xml)
  bin_path = xml.parent / info["bin_id"]
  if not bin_path.exists():
   raise FileNotFoundError(
    f"the Unisens binary {bin_path} is absent (Law 171)")
  n = int(bin_path.stat().st_size // 2)
  samples.append(Sample(
   id=xml.parent.name, index=i, path=bin_path,
   fs=info["sample_rate"], n_samples=n,
   n_channels=len(info["channels"]), channels=info["channels"],
   metadata={"unisens_xml": str(xml),
      "measurement_id": info["measurement_id"],
      "timestamp_start": info["timestamp_start"],
      "duration_s": info["duration"],
      "data_type": info["data_type"], "unit": info["unit"],
      **info["attrs"]}))
 return Dataset(key="cachet_cadb_mini", category=e["category"],
     format=e["format"], samples=samples,
     metadata={"source": e["source"], "license": e["license"],
        "cohorts": {"arrhythmia": len(samples)},
        "root": str(root), "n_sessions": len(samples)},
     reader=_READERS["cachet_cadb_mini"])


def load_cachet_cadb_mini() -> Dataset:
 """The CACHET-CADB Unisens: 2 ambulatory ECG sessions (1024 Hz)."""
 e = get_dataset("cachet_cadb_mini")
 root = Path(e["path"])
 sources = sorted(root.rglob("unisens.xml"))
 return _cached("cachet_cadb_mini", sources, _build_cachet_cadb_mini)


def _build_genome_fasta() -> Dataset:
 e = get_dataset("genome_grch38")
 root = Path(e["path"])
 files = [root / "Homo_sapiens.GRCh38.dna.chromosome.22.fa.gz",
    root / "Homo_sapiens.GRCh38.dna.chromosome.MT.fa.gz"]
 samples: list[Sample] = []
 total_bases = 0
 for f in files:
  if not f.exists():
   raise FileNotFoundError(f"the genome file {f} is absent (Law 171)")
  for header, offset, length, n_bases in _parse_fasta(f):
   seq_id = header.split()[0]
   samples.append(Sample(
    id=seq_id, index=len(samples), path=f, fs=None,
    n_samples=int(n_bases), n_channels=1, channels=("DNA",),
    metadata={"header": header, "file": f.name},
    offset=int(offset), length=int(length)))
   total_bases += int(n_bases)
 def _signal_iterator() -> Iterator[str]:
  for f in files:
   yield from _iter_fasta_signals(f)

 return Dataset(key="genome_grch38", category=e["category"],
     format=e["format"], samples=samples,
     metadata={"source": e["source"], "license": e["license"],
        "cohorts": {}, "root": str(root),
        "n_sequences": len(samples),
        "total_bases": total_bases},
     reader=_READERS["genome_grch38"],
     signal_iterator=_signal_iterator)


def load_genome_fasta() -> Dataset:
 """The GRCh38 FASTA: chromosome 22 + mitochondriae MT."""
 e = get_dataset("genome_grch38")
 root = Path(e["path"])
 sources = [root / "Homo_sapiens.GRCh38.dna.chromosome.22.fa.gz",
    root / "Homo_sapiens.GRCh38.dna.chromosome.MT.fa.gz"]
 return _cached("genome_grch38", sources, _build_genome_fasta)


def _build_clinvar_vcf() -> Dataset:
 e = get_dataset("clinvar")
 path = Path(e["path"])
 if not path.exists():
  raise FileNotFoundError(f"the ClinVar VCF {path} is absent (Law 171)")

 def _make_sample(fields, index):
  return Sample(
   id=f"{fields[0]}:{fields[1]}:{fields[3]}:{fields[4]}",
   index=index, path=path, fs=None, n_samples=1, n_channels=1,
   channels=("VARIANT",),
   metadata={"chrom": fields[0], "pos": int(fields[1]),
      "id": fields[2], "ref": fields[3], "alt": fields[4],
      "qual": fields[5], "filter": fields[6],
      "info": fields[7] if len(fields) > 7 else ""})

 def _getter(i: int) -> Sample:
  for j, (_off, _ln, fields) in enumerate(_parse_vcf_lines(path)):
   if j == i:
    return _make_sample(fields, j)
  raise IndexError(f"the ClinVar variant {i} is absent (Law 171)")

 def _iterator() -> Iterator[Sample]:
  for j, (_off, _ln, fields) in enumerate(_parse_vcf_lines(path)):
   yield _make_sample(fields, j)

 def _signal_iterator() -> Iterator[str]:
  for (_off, _ln, fields) in _parse_vcf_lines(path):
   yield fields[3] if len(fields) > 3 else ""

 # the count is read from the data (the registry's declared count is
 # VERIFIED by the test, never assumed)
 count = 0
 for _ in _parse_vcf_lines(path):
  count += 1
 lazy = LazySamples(count, _getter, _iterator)
 return Dataset(key="clinvar", category=e["category"], format=e["format"],
     samples=lazy,
     metadata={"source": e["source"], "license": e["license"],
        "cohorts": {}, "root": str(path),
        "n_variants": count},
     reader=_READERS["clinvar"], iterator=_iterator,
     signal_iterator=_signal_iterator)


def load_clinvar_vcf() -> Dataset:
 """The ClinVar VCF: 4,620,536 GRCh38 variants (streamed, never materialized)."""
 e = get_dataset("clinvar")
 # NOT disk-cached: the 4.6M-variant index is re-streamed (the parse is the
 # honest read; the in-memory cache holds the count within the process).
 return _cached("clinvar", [Path(e["path"])], _build_clinvar_vcf,
     cacheable=False)


def _build_viral_genomes() -> Dataset:
 e = get_dataset("viral_genomes")
 path = Path(e["path"])
 if not path.exists():
  raise FileNotFoundError(f"the viral FASTA {path} is absent (Law 171)")
 samples: list[Sample] = []
 total_bases = 0
 for header, offset, length, n_bases in _parse_fasta(path):
  seq_id = header.split()[0]
  samples.append(Sample(
   id=seq_id, index=len(samples), path=path, fs=None,
   n_samples=int(n_bases), n_channels=1, channels=("DNA",),
   metadata={"header": header},
   offset=int(offset), length=int(length)))
  total_bases += int(n_bases)
 return Dataset(key="viral_genomes", category=e["category"],
     format=e["format"], samples=samples,
     metadata={"source": e["source"], "license": e["license"],
        "cohorts": {}, "root": str(path),
        "n_sequences": len(samples),
        "total_bases": total_bases},
     reader=_READERS["viral_genomes"],
     signal_iterator=lambda: _iter_fasta_signals(path))


def load_viral_genomes() -> Dataset:
 """The NCBI RefSeq viral FASTA: 19,625 viral genomes."""
 e = get_dataset("viral_genomes")
 return _cached("viral_genomes", [Path(e["path"])], _build_viral_genomes)


def _build_fracatlas() -> Dataset:
 e = get_dataset("fracatlas")
 root = Path(e["path"])
 import pandas as pd
 from PIL import Image
 meta = pd.read_csv(root / "dataset.csv")
 meta_by_id = {row["image_id"]: row for _, row in meta.iterrows()}
 samples: list[Sample] = []
 for img in sorted((root / "images").rglob("*.jpg")):
  rel = img.relative_to(root / "images")
  directory = rel.parts[0]
  cohort = "fracture" if directory == "Fractured" else "healthy_control"
  row = meta_by_id.get(img.name, {})
  fractured = int(row["fractured"]) if "fractured" in row else int(
   cohort == "fracture")
  with Image.open(img) as im:
   w, h = im.size
   mode = im.mode
  samples.append(Sample(
   id=img.name, index=len(samples), path=img, fs=None,
   n_samples=int(h) * int(w), n_channels=1, channels=(mode,),
   metadata={"image_id": img.name, "directory": directory,
      "cohort": cohort, "fractured": fractured,
      "fracture_count": _jsonable(
       row.get("fracture_count", 0)),
      "width": int(w), "height": int(h)}))
 cohorts = {"healthy_control": int(sum(1 for s in samples
           if s.metadata["cohort"]
           == "healthy_control")),
    "fracture": int(sum(1 for s in samples
         if s.metadata["cohort"] == "fracture"))}
 return Dataset(key="fracatlas", category=e["category"], format=e["format"],
     samples=samples,
     metadata={"source": e["source"], "license": e["license"],
        "cohorts": cohorts, "root": str(root),
        "n_csv_rows": int(len(meta))},
     reader=_READERS["fracatlas"])


def load_fracatlas() -> Dataset:
 """The FracAtlas JPG X-rays: 4,085 images (719 fracture + 3,366 normal)."""
 e = get_dataset("fracatlas")
 root = Path(e["path"])
 sources = [root / "dataset.csv"] + sorted((root / "images").rglob("*.jpg"))
 return _cached("fracatlas", sources, _build_fracatlas)


#: The loader registry (the key -> the loader).
LOADERS = {
 "brugada_huca": load_brugada_huca,
 "mitdb": load_mitdb,
 "sph_mini": load_sph_mini,
 "cachet_cadb_mini": load_cachet_cadb_mini,
 "genome_grch38": load_genome_fasta,
 "clinvar": load_clinvar_vcf,
 "viral_genomes": load_viral_genomes,
 "fracatlas": load_fracatlas,
}


if __name__ == "__main__": # pragma: no cover
 for key, loader in LOADERS.items():
  ds = loader()
  print(f"{key:<18} {ds.category:<8} {ds.format:<8} n={ds.count}")
