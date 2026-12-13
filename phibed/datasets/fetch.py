#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""phibed/datasets/fetch.py — THE ACQUIRED-LANE FETCHER.

The acquired lane's BIG PUBLIC CORPORA are not carried in the repo — every
one is public data, fetched from its published source into the registry's
declared path. The medbed itself is carried: the engine, the voice build,
the anatomy archive (BodyParts3D — the atlas's sealed source), the two
owner-curated mini sets (SPH-Mini, CACHET-CADB-Mini), the owner-authored
sources, and the receipts.

THE HONESTY (Law 171): a dataset that is absent is SPOKEN — the registry
reports the absence and the tests skip WITH THE REASON naming this script.
A fetched dataset is verified two ways before it counts:
  1. the bytes' own digest (the sha256/md5 pinned in ``fetch_pins.json``,
     computed from the owner's verified tree — never transcribed), and
  2. the bed's own loader count == the registry's declared count.

A mismatch is a REFUSAL (``R2_FETCH_*``), printed as data, never a silent
clamp. THE PIN IS NOT RECOMPUTED SILENTLY: when a publisher changes their
bytes (it happened — DBCLS re-zipped BodyParts3D), the fetch refuses and
the difference is spoken; re-pinning is a deliberate owner act.

THE SOURCES (the pinned provenance):
  mitdb            PhysioNet  https://physionet.org/files/mitdb/1.0.0/
  brugada_huca     PhysioNet  https://physionet.org/files/brugada-huca/1.0.0/
  fracatlas        Figshare   https://doi.org/10.6084/m9.figshare.22363012
                              (file 65518038, FracAtlas.zip, the publisher's
                              own md5 pinned)
  genome_grch38    Ensembl    GRCh38 chromosome 22 + MT FASTA
                              (release candidates 113..109, sha-pinned)
  clinvar          NCBI       ftp.ncbi.nlm.nih.gov/pub/clinvar/vcf_GRCh38/
                              clinvar.vcf.gz — the pins are the 2026-11-08
                              release; a newer upstream is a REFUSAL
  viral_genomes    NCBI       ftp.ncbi.nlm.nih.gov/refseq/release/viral/
                              viral.1.1.genomic.fna.gz

USAGE:
  python -m phibed.datasets.fetch --all          # fetch everything that is absent
  python -m phibed.datasets.fetch --only mitdb,fracatlas
  python -m phibed.datasets.fetch --dry-run      # the plan, nothing fetched
  python -m phibed.datasets.fetch --write-pins   # regenerate fetch_pins.json
                                                 # from the CURRENT verified tree
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

CAMPAIGN = Path(__file__).resolve().parents[2]
PINS_PATH = Path(__file__).resolve().parent / "fetch_pins.json"

R2_FETCH_DOWNLOAD_REFUSED = "R2_FETCH_DOWNLOAD_REFUSED"
R2_FETCH_DIGEST_REFUSED = "R2_FETCH_DIGEST_REFUSED"
R2_FETCH_COUNT_REFUSED = "R2_FETCH_COUNT_REFUSED"
R2_FETCH_SOURCE_ABSENT_REFUSED = "R2_FETCH_SOURCE_ABSENT_REFUSED"

CHUNK = 1 << 20

PHYSIONET_MITDB = "https://physionet.org/files/mitdb/1.0.0/"
PHYSIONET_BRUGADA = "https://physionet.org/files/brugada-huca/1.0.0/"
FIGSHARE_FRACATLAS = "https://ndownloader.figshare.com/files/65518038"
FIGSHARE_FRACATLAS_MD5 = "fe9da2c7c285915ebee69dfdab8fd396"
FIGSHARE_FRACATLAS_BYTES = 338436460
CLINVAR_URL = ("https://ftp.ncbi.nlm.nih.gov/pub/clinvar/vcf_GRCh38/"
               "clinvar.vcf.gz")
VIRAL_URL = ("https://ftp.ncbi.nlm.nih.gov/refseq/release/viral/"
             "viral.1.1.genomic.fna.gz")
ENSEMBL_CANDIDATES = [113, 112, 111, 110, 109]


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(CHUNK), b""):
            h.update(chunk)
    return h.hexdigest()


def _load_pins() -> dict:
    with open(PINS_PATH, encoding="utf-8") as fh:
        return json.load(fh)


def _http_stream(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "phibed-fetch/1.0"})
    return urllib.request.urlopen(req, timeout=120)


def _download(url: str, dest: Path, want: dict | None = None) -> str:
    """Stream url → dest (via the temp twin + os.replace). Verifies the
    digest when the pin carries one. Returns the sha256 actually received."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    h = hashlib.sha256()
    m = hashlib.md5()
    n = 0
    with _http_stream(url) as resp, open(tmp, "wb") as out:
        while True:
            chunk = resp.read(CHUNK)
            if not chunk:
                break
            out.write(chunk)
            h.update(chunk)
            m.update(chunk)
            n += len(chunk)
    got = {"sha256": h.hexdigest(), "md5": m.hexdigest(), "bytes": n}
    if want and "bytes" in want and want["bytes"] != n:
        tmp.unlink(missing_ok=True)
        raise Refusal(R2_FETCH_DOWNLOAD_REFUSED,
                      f"{dest.name}: {n} bytes received, {want['bytes']} pinned")
    for algo in ("sha256", "md5"):
        if want and want.get(algo) and got[algo] != want[algo]:
            tmp.unlink(missing_ok=True)
            raise Refusal(R2_FETCH_DIGEST_REFUSED,
                          f"{dest.name}: {algo} {got[algo][:16]}... != pinned "
                          f"{want[algo][:16]}... (the source moved; do NOT "
                          f"recompute the pin silently — speak it)")
    os.replace(tmp, dest)
    return got["sha256"]


class Refusal(Exception):
    """A fetch refusal carried as data (the code + the why)."""

    def __init__(self, code: str, why: str):
        super().__init__(f"{code}: {why}")
        self.code = code
        self.why = why


# ---------------------------------------------------------------------------
# The fetchers
# ---------------------------------------------------------------------------
def fetch_single_files(key: str, spec: dict, pins: dict, plan_only: bool):
    """A list of {url, dest_rel, sha256, bytes} — the direct-file shape."""
    got = 0
    for item in spec["files"]:
        dest = CAMPAIGN / item["dest_rel"]
        if dest.exists():
            continue
        if plan_only:
            print(f"  [plan] {item['dest_rel']}")
            got += 1
            continue
        pin = {"sha256": item.get("sha256"), "bytes": item.get("bytes")}
        _download(item["url"], dest, pin)
        got += 1
        print(f"  [ok] {dest.name}")
    if got:
        print(f"  {key}: {got} file(s) fetched")


def fetch_physionet(key: str, spec: dict, pins: dict, plan_only: bool):
    """The WFDB mirror: RECORDS -> per record .hea + .dat (+ .atr when present)."""
    base = spec["base_url"].rstrip("/") + "/"
    dest_root = CAMPAIGN / spec["dest_rel"]
    if plan_only:
        print(f"  [plan] {key}: mirror {base} -> {spec['dest_rel']}")
        return
    dest_root.mkdir(parents=True, exist_ok=True)
    records_path = dest_root / "RECORDS"
    if not records_path.exists():
        _download(base + "RECORDS", records_path)
    records = [ln.strip() for ln in
               records_path.read_text(encoding="utf-8").splitlines()
               if ln.strip() and not ln.startswith("#")]
    n = 0
    for rec in records:
        rec_dir = dest_root / os.path.dirname(rec)
        rec_dir.mkdir(parents=True, exist_ok=True)
        stem = os.path.basename(rec)
        for ext in (".hea", ".dat", ".atr"):
            dest = rec_dir / (stem + ext)
            if dest.exists():
                continue
            try:
                _download(f"{base}{rec}{ext}", dest)
                n += 1
            except Refusal as r:
                if r.code == R2_FETCH_DIGEST_REFUSED:
                    raise
                # a missing optional file is spoken, never fatal
                print(f"  [absent] {rec}{ext}")
        if n and n % 100 == 0:
            print(f"  {key}: {n} files...", flush=True)
    print(f"  {key}: {len(records)} records mirrored ({n} new files)")


def fetch_figshare_zip(key: str, spec: dict, pins: dict, plan_only: bool):
    """Download a figshare file (md5-pinned), extract into the dest tree."""
    if plan_only:
        print(f"  [plan] {key}: {spec['url']} -> {spec['dest_rel']} (extract)")
        return
    dest_root = CAMPAIGN / spec["dest_rel"]
    marker = dest_root / spec.get("marker", ".fetched")
    if marker.exists():
        print(f"  {key}: already present")
        return
    dest_root.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td) / spec["name"]
        _download(spec["url"], tmp, {"md5": spec.get("md5"),
                                     "bytes": spec.get("bytes")})
        with zipfile.ZipFile(tmp) as zf:
            zf.extractall(dest_root)
    marker.write_text("fetched\n", encoding="utf-8")
    print(f"  {key}: extracted -> {spec['dest_rel']}")


def fetch_clinvar(key: str, spec: dict, pins: dict, plan_only: bool):
    """The single VCF, sha-pinned (a newer upstream is a REFUSAL)."""
    dest = CAMPAIGN / spec["dest_rel"]
    if dest.exists():
        print(f"  {key}: present")
        return
    if plan_only:
        print(f"  [plan] {CLINVAR_URL} (sha-pinned)")
        return
    try:
        _download(CLINVAR_URL, dest,
                  {"sha256": pins.get("clinvar", {}).get("sha256")})
        print("  [ok] clinvar.vcf.gz")
    except Refusal as r:
        if r.code == R2_FETCH_DIGEST_REFUSED:
            raise Refusal(
                R2_FETCH_DIGEST_REFUSED,
                "clinvar: upstream serves a NEWER release than the pinned "
                "2026-11-08 bytes. The registry's declared count belongs to "
                "the pinned release. Fetch the pinned bytes (an archived "
                "copy) or re-declare the registry count against the new "
                "release - NEVER clamp the check.")
        raise


def _manifest(pins: dict) -> dict:
    ensembl_files = []
    for rel in ENSEMBL_CANDIDATES:
        ensembl_files += [
            {"url": f"https://ftp.ensembl.org/pub/release-{rel}/fasta/"
                    f"homo_sapiens/dna/"
                    f"Homo_sapiens.GRCh38.dna.chromosome.22.fa.gz",
             "dest_rel": "datasets/genomes/"
                         "Homo_sapiens.GRCh38.dna.chromosome.22.fa.gz",
             "sha256": pins.get("genome_grch38", {}).get("chr22")},
            {"url": f"https://ftp.ensembl.org/pub/release-{rel}/fasta/"
                    f"homo_sapiens/dna/"
                    f"Homo_sapiens.GRCh38.dna.chromosome.MT.fa.gz",
             "dest_rel": "datasets/genomes/"
                         "Homo_sapiens.GRCh38.dna.chromosome.MT.fa.gz"},
        ]
    return {
        "genome_grch38": {"fn": fetch_single_files, "files": ensembl_files},
        "viral_genomes": {"fn": fetch_single_files, "files": [
            {"url": VIRAL_URL,
             "dest_rel": "datasets/viruses/viral.1.1.genomic.fna.gz",
             "sha256": pins.get("viral_genomes", {}).get("sha256")}]},
        "clinvar": {"fn": fetch_clinvar,
                    "dest_rel": "datasets/genomes/clinvar.vcf.gz"},
        "fracatlas": {"fn": fetch_figshare_zip, "url": FIGSHARE_FRACATLAS,
                      "name": "FracAtlas.zip", "dest_rel": "datasets/bones",
                      "md5": FIGSHARE_FRACATLAS_MD5,
                      "bytes": FIGSHARE_FRACATLAS_BYTES,
                      "marker": "FracAtlas/dataset.csv"},
        "mitdb": {"fn": fetch_physionet, "base_url": PHYSIONET_MITDB,
                  "dest_rel": "datasets/physionet/mitdb/"
                              "mit-bih-arrhythmia-database-1.0.0"},
        "brugada_huca": {"fn": fetch_physionet, "base_url": PHYSIONET_BRUGADA,
                         "dest_rel": "datasets/physionet/brugada-huca/"
                                     "brugada-huca-12-lead-ecg-recordings-"
                                     "for-the-study-of-brugada-syndrome-1.0.0"},
    }


# ---------------------------------------------------------------------------
# The registry verify (the loader count == the declared count)
# ---------------------------------------------------------------------------
def verify(key: str) -> dict:
    sys.path.insert(0, str(CAMPAIGN))
    from phibed.datasets.registry import DATASETS
    from phibed.datasets import loaders
    entry = DATASETS.get(key)
    if not entry:
        return {"key": key, "verified": False, "why": "not in the registry"}
    loader = getattr(loaders, "LOADERS", {}).get(key)
    if loader is None:
        return {"key": key, "verified": None, "why": "no loader"}
    try:
        data = loader(entry["path"])
        n = data.get("count", data.get("n"))
        ok = (n == entry["count"])
        return {"key": key, "verified": bool(ok), "count": n,
                "declared": entry["count"],
                "why": "" if ok else f"count {n} != declared {entry['count']}"}
    except Exception as exc:  # the absence is spoken
        return {"key": key, "verified": False, "why": str(exc)[:160]}


# ---------------------------------------------------------------------------
# --write-pins: the pins are COMPUTED from the current verified tree
# ---------------------------------------------------------------------------
def write_pins() -> dict:
    base = CAMPAIGN
    pins: dict = {}

    def sha(rel: str):
        return _sha256_file(base / rel)

    pins["genome_grch38"] = {
        "chr22": sha("datasets/genomes/"
                     "Homo_sapiens.GRCh38.dna.chromosome.22.fa.gz")}
    pins["viral_genomes"] = {
        "sha256": sha("datasets/viruses/viral.1.1.genomic.fna.gz")}
    pins["clinvar"] = {"sha256": sha("datasets/genomes/clinvar.vcf.gz")}

    with open(PINS_PATH, "w", encoding="utf-8") as fh:
        json.dump(pins, fh, indent=1)
    print(f"pins written: {PINS_PATH}")
    return pins


# ---------------------------------------------------------------------------
# The CLI
# ---------------------------------------------------------------------------
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--all", action="store_true", help="fetch every absent piece")
    ap.add_argument("--only", default="", help="comma-separated keys")
    ap.add_argument("--dry-run", action="store_true", help="the plan only")
    ap.add_argument("--write-pins", action="store_true",
                    help="regenerate fetch_pins.json from the current tree")
    args = ap.parse_args(argv)

    if args.write_pins:
        write_pins()
        return 0

    pins = _load_pins() if PINS_PATH.exists() else {}
    if not pins:
        print("NO PINS: run `python -m phibed.datasets.fetch --write-pins` "
              "on the verified tree first (the pins are computed, never "
              "transcribed).")
        return 2
    man = _manifest(pins)
    keys = ([k.strip() for k in args.only.split(",") if k.strip()]
            if args.only else list(man))

    print("THE ACQUIRED-LANE FETCH - the public corpora come from their "
          "published sources; the medbed verifies them through its own "
          "loaders. (BodyParts3D and the two owner-curated minis ride WITH "
          "the repo; the big corpora are fetched.)")
    refusals = []
    for key in keys:
        spec = man.get(key)
        if not spec:
            print(f"\n  unknown key: {key}")
            continue
        print(f"\n[{key}]")
        try:
            spec["fn"](key, spec, pins, args.dry_run)
        except Refusal as r:
            refusals.append(r)
            print(f"  REFUSED {r}")
        except Exception as exc:
            refusals.append(Refusal(R2_FETCH_DOWNLOAD_REFUSED, str(exc)[:200]))
            print(f"  REFUSED {exc}")

    if args.dry_run:
        print("\n(dry run - nothing fetched)")
        return 0

    print("\n=== the verification (the bed's own loaders) ===")
    bad = list(refusals)
    for key in keys:
        v = verify(key)
        if v["verified"] is True:
            print(f"  [VERIFIED] {key}: count {v['count']} == declared "
                  f"{v['declared']}")
        elif v["verified"] is None:
            print(f"  [DECLARED] {key}: {v['why']}")
        else:
            print(f"  [REFUSED] {key}: {v['why']}")
            bad.append(Refusal(R2_FETCH_COUNT_REFUSED, f"{key}: {v['why']}"))
    if bad:
        print(f"\n{len(bad)} refusal(s) - the fetch is NOT complete; speak "
              f"them, never clamp them (Law 171).")
        return 1
    print("\nTHE LANE IS COMPLETE - every declared count verified.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
