# -*- coding: utf-8 -*-
"""
phibed/agreement.py — the CONVENTIONAL AGREEMENT CHECKER (LC-12, DoD S2).

The lost connection repaired: "our findings never checked against
conventional instruments reading the same subject". The bed does NOT defer
to conventional medicine — it NAMES WHERE ITS FINDINGS AGREE with a
conventional reader of the same physiology, and SPEAKS uncertainty where
they diverge. A disagreement downgrades the finding to UNCERTAIN, flagged in
the record, never dropped, never hidden (the healing stays the field's work;
honesty = verdict codes only).

THE DIRECTION SEMANTICS (encoded exactly)
-----------------------------------------
The conventional metric must sit on the side of its cohort mean that the
field's C implies:

  coupled_baseline = couple(cohort_mean, spec.half_scale, spec.direction)
      (the cohort mean — the SAME face the conventional side compares
      against — coupled through the lane's DECLARED spec in
      ``datasets/coupling.py`` COUPLING; the field side of one mean)

  C_side  = C above/below the coupled_baseline (the field's position)
  observed = value above/below the cohort_mean   (the witness's position)
  predicted = C_side translated through the lane's DECLARED direction:
      direction +1  -> the like side   (C above baseline predicts the
                                        metric above its cohort mean)
      direction -1  -> the flip side   (C above baseline predicts the
                                        metric below its cohort mean)
  AGREE    predicted == observed
  UNCERTAIN predicted != observed  -> spoken explains BOTH sides; the
            finding is downgraded and flagged, never dropped
  UNKNOWN  either face uncomputable -> the missing face SPOKEN (Law 171:
            never guess a side, never 0-fill a mean)

The finding may declare ``expected_direction`` (below_cohort /
above_cohort) — the direction the finding itself asserts for "C above the
baseline predicts the metric below/above its cohort mean". It is recorded
and spoken; when it contradicts the lane's own coupling direction the record
says so. The verdict stands on the lane's DECLARED physics, not on the
finding's self-description.

THE FLOORS (Law 171 — the floor set is phi^-1 the ground + phi^-3 the deep
floor; phi^-2 is a READING, not a floor)
-----------------------------------------
A C AT the phi^-1 ground (or at the deep floor) is a LEGITIMATE never-zero
READING, not an error: the side machinery proceeds and the check lands
AGREE or UNCERTAIN — never UNKNOWN. A C BELOW the deep floor (void_guard =
phi^-3) crosses the floor set: no lawful reading exists there, and the
check reads UNKNOWN with the crossing SPOKEN. A C exactly AT its coupled
baseline (and a value exactly AT its cohort mean) makes NO side-call:
UNKNOWN, spoken — neither side, never a guessed tie-break.

THE WITNESSES (SOURCES — cross-examination with witnesses already in the
building; no downloads, no new dataset formats)
-----------------------------------------
Populated ONLY with readers that actually resolve to BUILT tables (each
reader returns ``{source, metric, value, cohort_mean, n}`` computed from the
built dataset tables, or ``{available: False, spoken: ...}`` when its
backing table is absent — ABSENT-as-data, never a fake mean, never an
invented cohort). The ``value`` a reader carries for a structure consult is
the DECLARED leading-row read of its built table (the table's own first
feature — spoken with its row id; the bed consults the witness's table, not
a live capture), except the ICD reader whose per-structure read is the
structure's own token-hit count.

RESOLVED on this estate (the built tables behind them):
  mitdb     the MIT-BIH WFDB (48 records; ``load_mitdb``) -> the ECG RMSSD
            cohort (``features.ecg_features``; the ecg lane, rung 5).
  fracatlas the FracAtlas JPG X-rays (4,085 images; ``load_fracatlas``) ->
            the edge-density cohort (``features.xray_features``; the bone
            lane, rung 3).
  clinvar   the ClinVar VCF channel (``diagnoses.readout.clinvar_channel``:
            the register's genes over the DECLARED 200,000-variant sample)
            -> the pathogenicity-score cohort (the clinvar lane, rung 6).
  icd       the ICD-10-CM register (74,879 codes) + the atlas address book
            -> the token-hit cohort. The nosology is a CLASSIFICATION, not
            a same-physiology instrument: its reader resolves, but it binds
            NO atlas structure and carries NO coupling lane — a check
            against it reads UNKNOWN with that absence SPOKEN.

DECLARED NOT BUILT (absent is spoken in prose too, Law 171): a laboratory
witness (blood panels — no lab table exists in the estate) and an MRI /
cross-sectional imaging witness (no DICOM table is built). When such tables
land in ``datasets/``, their readers join SOURCES here.

THE BINDINGS (BINDINGS — which structure is cross-examined by which
witness; DECLARED, spoken in ``basis()``)
-----------------------------------------
  heart -> (mitdb, rmssd_ms);  femur / humerus / tibia / rib / mandible /
  bone organ -> (fracatlas, edge_density);  spleen -> (clinvar,
  pathogenicity_score). Structures without a binding contribute NOTHING to
  the diagnose lane's ``agreements`` (their absence is spoken once, in
  ``agreements_basis`` — never per-structure; that would flood the record).

THE COHORT MEANS are computed over the built rows and cached module-level;
the heavy sweeps (the mitdb feature pass, the FracAtlas pixel pass) are
also cached on disk under ``datasets/cache/`` keyed by source + metric +
the loaders' source stamp (the SAME cache convention ``loaders._cached``
established; a second metric on a witness is a SECOND cache file, never a
borrowed cohort) — a real computed cache, never a fake mean; the row count
is SPOKEN in every result as ``n`` (None = spoken-absent; a cohort of
absurd n is fine as long as n is SPOKEN — honesty, not significance
theater).

THE VERDICT: the check is a DECLARED comparator over REAL built tables
(``[DECLARED]``); the faces carry their provenance in ``provenance``.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

from phibed import VOID_GUARD
from phibed.datasets.coupling import COUPLING, COUPLED_FLOOR, couple

#: The campaign root (phibed/agreement.py -> 17_PHI_BED_CAMPAIGN).
_CAMPAIGN = Path(__file__).resolve().parents[1]

#: The loaders' metadata-cache dir (the SAME convention ``loaders._cached``
#: established; the cohort-stat caches live beside the loaders' own).
_CACHE_DIR = _CAMPAIGN / "phibed" / "datasets" / "cache"

#: The declared directions a finding may declare (its own assertion face).
_DIRECTIONS = ("below_cohort", "above_cohort")

#: The lane per witness source (the coupling lane behind the conventional
#: table). ``None`` = the witness carries no declared coupling lane (the
#: field side of that pairing is NOT BUILT — checks read UNKNOWN, spoken).
_SOURCE_LANE = {"mitdb": "ecg", "fracatlas": "bone", "clinvar": "clinvar",
  "icd": None}

#: The DECLARED bindings: which atlas structure is cross-examined by which
#: witness (source, metric). The lane's declared coupling direction (+1 ->
#: above_cohort, -1 -> below_cohort) rules the prediction — one source of
#: truth, spoken. A finding MAY declare ``expected_direction`` (it is
#: recorded, echoed in ``spoken``, and a contradiction with the lane is
#: flagged); the T05 diagnose wiring passes none — the lane's declared
#: coupling direction speaks the prediction alone.
BINDINGS: dict[str, tuple[str, str]] = {
 "heart": ("mitdb", "rmssd_ms"),
 "femur": ("fracatlas", "edge_density"),
 "humerus": ("fracatlas", "edge_density"),
 "tibia": ("fracatlas", "edge_density"),
 "rib": ("fracatlas", "edge_density"),
 "mandible": ("fracatlas", "edge_density"),
 "bone organ": ("fracatlas", "edge_density"),
 "spleen": ("clinvar", "pathogenicity_score"),
}

#: The DECLARED not-built witnesses (absent is spoken in prose, Law 171).
NOT_BUILT: dict[str, str] = {
 "labs": ("no laboratory table (blood panels) is built in the estate — "
   "the witness is declared not built (Law 171)"),
 "imaging_mri": ("no cross-sectional imaging table (DICOM/MRI) is built "
   "in the estate — the witness is declared not built (Law 171)"),
}

#: The ICD register's data file (the icd witness's built table probe).
_ICD_REGISTER = _CAMPAIGN / "phibed" / "diagnoses" / "data" / \
 "icd10cm_codes_2027.txt"


# ---------------------------------------------------------------------------
# The cohort statistics (the built rows; module memo + the loaders' disk
# cache convention — a real computed cache keyed by source + metric + the
# source stamp; a metric never borrows another metric's cohort)
# ---------------------------------------------------------------------------

def _cache_path(source: str, metric: str, stamp: str) -> Path:
 """The cache file for ONE (source, metric, stamp) cohort — the metric is
 in the NAME, so a second metric on a witness is a second file, never a
 silent inheritance of the first's cohort."""
 return _CACHE_DIR / f"agreement-{source}-{metric}-{stamp}.json"


def _load_stat_cache(source: str, metric: str, stamp: str) -> dict | None:
 """Accept a cached cohort doc ONLY when BOTH belts hold: the file is
 named for this (source, metric, stamp) AND the doc inside declares the
 same metric (belt 2: a stamped-but-mislabeled doc is rejected and the
 cohort recomputes — never a borrowed cohort under the wrong name)."""
 try:
  doc = json.loads(_cache_path(source, metric,
    stamp).read_text(encoding="utf-8"))
 except (OSError, ValueError):
  return None
 if doc.get("sources_stamp") == stamp and doc.get("metric") == metric:
  return doc
 return None


def _store_stat_cache(source: str, metric: str, stamp: str,
   doc: dict) -> None:
 try:
  _CACHE_DIR.mkdir(parents=True, exist_ok=True)
  _cache_path(source, metric, stamp).write_text(
   json.dumps(doc, indent=1, ensure_ascii=False), encoding="utf-8")
 except OSError:
  pass # an unwritable cache is spoken by the recomputation cost, never
  # a failure — the stat itself is unchanged (Law 171)


_STATS_MEMO: dict[tuple[str, str], dict | None] = {}


def _cohort_stat(source: str, metric: str) -> dict | None:
 """The cohort face for (source, metric) over the BUILT rows:
 ``{cohort_mean, n, value, value_id, spoken}`` — or ``None`` when the
 cohort cannot be computed (the caller speaks the missing face, Law 171;
 never a 0-filled mean). Cached module-level; the heavy sweeps also cached
 on disk under ``datasets/cache/`` (the loaders' stamp convention).
 """
 key = (source, metric)
 if key in _STATS_MEMO:
  return _STATS_MEMO[key]
 stat = _compute_cohort_stat(source, metric)
 _STATS_MEMO[key] = stat
 return stat


def _compute_cohort_stat(source: str, metric: str) -> dict | None:
 if source == "mitdb" and metric == "rmssd_ms":
  return _mitdb_stat()
 if source == "fracatlas" and metric == "edge_density":
  return _fracatlas_stat()
 if source == "clinvar" and metric == "pathogenicity_score":
  return _clinvar_stat()
 if source == "icd" and metric == "icd_token_hits":
  return _icd_stat(None)
 return None


def _mitdb_stat() -> dict | None:
 """The ECG RMSSD cohort over the built mitdb rows (each record's first
 30-s window, ``ecg_features`` — the SAME feature the field couples); the
 cohort's n is the built row count, SPOKEN, never assumed."""
 try:
  from phibed.datasets.loaders import _source_stamp, load_mitdb
  from phibed.datasets.registry import get_dataset
  root = Path(get_dataset("mitdb")["path"])
  stamp = _source_stamp(sorted(root.glob("*.hea")))
 except Exception as exc: # the registry/paths themselves are absent
  return {"available": False,
    "spoken": f"the mitdb table cannot be resolved: {exc} (Law 171)"}
 cached = _load_stat_cache("mitdb", "rmssd_ms", stamp)
 if cached is not None:
  return _stat_from_cache(cached, "mitdb")
 try:
  ds = load_mitdb()
  rows = []
  for i, sample in enumerate(ds.samples):
   signal = ds.get_signal(i)
   feats = _ecg_features_safe(signal, sample.fs, sample.n_channels)
   if feats is None:
    continue
   rows.append((feats, sample.id))
 except Exception as exc:
  return {"available": False,
    "spoken": f"the mitdb table could not be read: {exc} (Law 171)"}
 vals = [v for v, _ in rows if v is not None]
 if not vals:
  return {"available": False,
    "spoken": ("the mitdb table yielded no readable RMSSD rows — "
      "the cohort is empty (Law 171)")}
 doc = {"source": "mitdb", "metric": "rmssd_ms",
   "cohort_mean": sum(vals) / len(vals), "n": len(vals),
   "value": vals[0], "value_id": rows[0][1],
   "sources_stamp": stamp,
   "spoken": ("the ECG RMSSD cohort computed from the built mitdb "
     "records' first 30-s windows (features.ecg_features)")}
 _store_stat_cache("mitdb", "rmssd_ms", stamp, doc)
 return doc


def _fracatlas_stat() -> dict | None:
 """The edge-density cohort over the built FracAtlas rows (the 4,085
 X-rays' pixel gradients, ``xray_features`` — the SAME feature the field
 couples). Heavy: cached on disk under the loaders' stamp."""
 try:
  from phibed.datasets.loaders import _source_stamp, load_fracatlas
  from phibed.datasets.registry import get_dataset
  root = Path(get_dataset("fracatlas")["path"])
  stamp = _source_stamp([root / "dataset.csv"]
    + sorted((root / "images").rglob("*.jpg")))
 except Exception as exc:
  return {"available": False,
    "spoken": f"the fracatlas table cannot be resolved: {exc} (Law 171)"}
 cached = _load_stat_cache("fracatlas", "edge_density", stamp)
 if cached is not None:
  return _stat_from_cache(cached, "fracatlas")
 try:
  ds = load_fracatlas()
  rows = []
  for i in range(ds.count):
   image = ds.get_signal(i)
   feats = _xray_features_safe(image)
   if feats is None:
    continue
   rows.append((feats, ds.samples[i].id))
 except Exception as exc:
  return {"available": False,
    "spoken": f"the fracatlas table could not be read: {exc} (Law 171)"}
 vals = [v for v, _ in rows if v is not None]
 if not vals:
  return {"available": False,
    "spoken": ("the fracatlas table yielded no readable edge-density "
      "rows — the cohort is empty (Law 171)")}
 doc = {"source": "fracatlas", "metric": "edge_density",
   "cohort_mean": sum(vals) / len(vals), "n": len(vals),
   "value": vals[0], "value_id": rows[0][1],
   "sources_stamp": stamp,
   "spoken": ("the edge-density cohort computed from the built "
     "FracAtlas X-rays' pixel gradients (features.xray_features)")}
 _store_stat_cache("fracatlas", "edge_density", stamp, doc)
 return doc


def _clinvar_stat() -> dict | None:
 """The pathogenicity cohort from the BUILT ClinVar channel
 (``diagnoses.readout.clinvar_channel`` — the register's genes over the
 DECLARED sample; REUSED, never recomputed)."""
 try:
  from phibed.diagnoses.readout import clinvar_channel
  channel = clinvar_channel()
 except Exception as exc:
  return {"available": False,
    "spoken": f"the ClinVar channel could not be read: {exc} (Law 171)"}
 mean = channel.get("mean_pathogenicity")
 n = int(channel.get("n_variants") or 0)
 if mean is None or n < 1:
  return {"available": False,
    "spoken": ("the ClinVar channel carries no pathogenicity cohort — "
      "absent is spoken (Law 171)")}
 preview = channel.get("preview") or []
 lead = preview[0] if preview else {}
 return {"source": "clinvar", "metric": "pathogenicity_score",
   "cohort_mean": float(mean), "n": n,
   "value": (float(lead["pathogenicity_score"])
     if lead.get("pathogenicity_score") is not None else None),
   "value_id": lead.get("id"),
   "spoken": ("the ClinVar pathogenicity cohort from the BUILT channel "
     "(the register's genes over the DECLARED sample of the ClinVar "
     f"VCF, limit {channel.get('limit')}); the leading variant's "
     "score is the declared representative read")}


def _icd_stat(subject: str | None) -> dict | None:
 """The ICD token-hit cohort over the atlas address book's structures
 (the BUILT register + book; the per-structure read is the structure's own
 token-hit count — legitimately subject-specific)."""
 try:
  from phibed.atlas.address_book import load_address_book
  from phibed.diagnoses.links import icd_index, tokenize
  hits = {}
  for row in load_address_book().list_addresses()["addresses"]:
   toks = set(tokenize(row["name"]))
   hit = len({code for tok in toks
     for code in icd_index().get(tok, ())})
   hits[row["name"]] = hit
 except Exception as exc:
  return {"available": False,
    "spoken": f"the ICD register could not be read: {exc} (Law 171)"}
 if not hits:
  return {"available": False,
    "spoken": "the address book is empty — the cohort is empty (Law 171)"}
 vals = list(hits.values())
 return {"source": "icd", "metric": "icd_token_hits",
   "cohort_mean": sum(vals) / len(vals), "n": len(vals),
   "value": (float(hits[subject]) if subject in hits else None),
   "value_id": subject,
   "spoken": ("the ICD token-hit cohort over the atlas address book's "
     "structures (the BUILT register's descriptions; the "
     "structure's own token-hit count is the subject read; the "
     "nosology binds no coupling lane)")}


def _stat_from_cache(doc: dict, source: str) -> dict:
 out = dict(doc)
 out["available"] = True
 out["spoken"] = (f"the {source} cohort stats read from the computed "
   "disk cache (source+metric+stamp-validated; the loaders' cache "
   "convention)")
 return out


def _ecg_features_safe(signal, fs, n_channels):
 """The ECG RMSSD from the record's own samples (None when unreadable)."""
 try:
  from phibed.datasets.features import ecg_features
  return ecg_features(signal, fs, n_channels).get("rmssd_ms")
 except Exception:
  return None


def _xray_features_safe(image):
 """The X-ray edge density from the image's own pixels (None when
 unreadable)."""
 try:
  from phibed.datasets.features import xray_features
  return xray_features(image).get("edge_density")
 except Exception:
  return None


# ---------------------------------------------------------------------------
# The SOURCES registry (populated ONLY with witnesses that resolve)
# ---------------------------------------------------------------------------

def _stat_reader(source: str, metric: str, noun: str):
 """The witness-reader FACTORY: one body behind the cohort-stat witnesses
 (the mitdb / fracatlas / clinvar shapes are byte-identical — the stat or
 its absence, spoken; only the ICD reader differs, its per-structure read
 being subject-specific). The fallback ``noun`` names the witness in the
 uncomputable-cohort spoken, per Law 171."""
 def reader(called_source: str, called_metric: str,
    subject: str | None = None):
  stat = _cohort_stat(source, metric)
  if stat is None or not stat.get("available", True):
   return {"available": False, "source": called_source,
     "metric": called_metric,
     "spoken": (stat or {}).get("spoken",
       f"the {noun} cohort mean is uncomputable (Law 171)")}
  return {"available": True, "source": source, "metric": metric,
    "value": stat.get("value"), "value_id": stat.get("value_id"),
    "cohort_mean": stat["cohort_mean"], "n": stat["n"],
    "spoken": stat.get("spoken", "")}
 return reader


def _icd_reader(source: str, metric: str, subject: str | None = None):
 """The ICD witness: the token-hit cohort over the address book (the
 subject read is the structure's own token-hit count)."""
 stat = _cohort_stat("icd", "icd_token_hits")
 if stat is None or not stat.get("available", True):
  return {"available": False, "source": source, "metric": metric,
    "spoken": (stat or {}).get("spoken",
      "the ICD cohort mean is uncomputable (Law 171)")}
 value = stat.get("value")
 value_id = stat.get("value_id")
 if subject is not None:
  fresh = _icd_stat(subject)
  if fresh is not None and fresh.get("available", True):
   value, value_id = fresh.get("value"), fresh.get("value_id")
 return {"available": True, "source": "icd", "metric": "icd_token_hits",
   "value": value, "value_id": value_id,
   "cohort_mean": stat["cohort_mean"], "n": stat["n"],
   "spoken": stat.get("spoken", "")}


def _table_exists(path: Path) -> bool:
 try:
  return path.exists()
 except OSError:
  return False


def _resolve_sources() -> dict:
 """The registry: ONLY the witnesses whose backing tables actually resolve
 on this estate (a dead witness never squats in SOURCES; the absent ones
 are declared NOT BUILT in the docstring, Law 171)."""
 from phibed.datasets.registry import get_dataset
 sources: dict = {}
 try:
  if _table_exists(Path(get_dataset("mitdb")["path"])):
   sources["mitdb"] = _stat_reader("mitdb", "rmssd_ms", "mitdb")
  if _table_exists(Path(get_dataset("fracatlas")["path"])):
   sources["fracatlas"] = _stat_reader("fracatlas", "edge_density",
     "fracatlas")
  if _table_exists(Path(get_dataset("clinvar")["path"])):
   sources["clinvar"] = _stat_reader("clinvar", "pathogenicity_score",
     "ClinVar")
 except Exception:
  pass # a broken registry leaves the witness unregistered — the checks
  # then read UNKNOWN with the absence spoken (Law 171)
 if _table_exists(_ICD_REGISTER):
  sources["icd"] = _icd_reader
 return sources


#: The witnesses (populated ONLY with readers that resolve to built tables;
#: the not-built ones are declared in the module docstring + NOT_BUILT).
SOURCES: dict = _resolve_sources()


def basis() -> dict:
 """The lane's basis, spoken ONCE (the sources consulted, the bindings,
 the not-built witnesses) — never per-structure."""
 return {"sources": sorted(SOURCES),
   "declared_sources": ["clinvar", "fracatlas", "icd", "mitdb"],
   "bindings": dict(sorted(BINDINGS.items())),
   "not_built": dict(sorted(NOT_BUILT.items()))}


# ---------------------------------------------------------------------------
# The pure comparator
# ---------------------------------------------------------------------------

def _finite(value) -> bool:
 return (isinstance(value, (int, float))
   and not isinstance(value, bool)
   and math.isfinite(float(value)))


def _side(value: float, reference: float) -> str | None:
 """The above/below side of ``value`` against ``reference`` — ``None``
 when they tie (no side; the caller speaks it, never a guessed side)."""
 if value > reference:
  return "above_cohort"
 if value < reference:
  return "below_cohort"
 return None


def _predict(c_side: str, direction: int) -> str:
 """The predicted metric side: C's side translated through the lane's
 DECLARED coupling direction (+1 like sides, -1 flipped)."""
 if direction > 0:
  return c_side
 return ("above_cohort" if c_side == "below_cohort"
   else "below_cohort")


def _unknown(structure, rung, C, spoken: str, verdict: str = "[DECLARED]") \
  -> dict:
 """The UNKNOWN result: the missing face SPOKEN, the lawful echoes kept."""
 return {"structure": structure, "rung": rung, "C": C,
   "coupled_baseline": None, "cohort_mean": None,
   "predicted_side": None, "observed_side": None,
   "agreement": "UNKNOWN", "spoken": spoken, "verdict": verdict,
   "n": None, "source": None, "metric": None,
   "conventional_value": None, "expected_direction": None,
   "provenance": {"note": spoken}}


def check_finding(finding: dict) -> dict:
 """The pure comparator: the bed's finding vs the conventional witness on
 the same physiology.

 Output: ``{"structure", "rung", "C", "coupled_baseline", "cohort_mean",
 "predicted_side", "observed_side", "agreement" in {AGREE, UNCERTAIN,
 UNKNOWN}, "spoken", "verdict"}`` plus the spoken extras (``n`` / the
 witness source+metric / the conventional value / the finding's declared
 direction / ``provenance``). Every face uncomputable reads UNKNOWN with
 the missing face SPOKEN (Law 171) — never a guessed side, never a
 0-filled mean; the C faces respect the floor set (a C at the phi^-1
 ground or the deep floor is a LAWFUL reading that proceeds; a C below
 the deep floor is unfloorable and reads UNKNOWN, spoken).
 """
 structure = finding.get("structure")
 rung = finding.get("rung")
 C = finding.get("C")
 conv = finding.get("conventional")
 if not isinstance(conv, dict):
  return _unknown(structure, rung, C,
    "the finding declares no conventional face — the cross-examination "
    "has no witness to hear (Law 171)")
 source = conv.get("source")
 metric = conv.get("metric")
 if source not in SOURCES:
  return _unknown(structure, rung, C,
    f"the conventional source {source!r} is not in the witnesses "
    f"registry ({sorted(SOURCES)}) — the witness is not in the "
    "building; absent is spoken, never invented (Law 171)")
 expected = conv.get("expected_direction")
 declared_note = ""
 if expected is not None and expected not in _DIRECTIONS:
  return _unknown(structure, rung, C,
    f"the finding's declared expected_direction {expected!r} is not a "
    f"declared direction ({'/'.join(_DIRECTIONS)}) — the declaration "
    "face is malformed and no side is read (Law 171)")
 if expected is None:
  declared_note = ("the finding declares no expected_direction (spoken, "
    "Law 171); the lane's coupling direction spoke the prediction; ")
 # -- the field's C face (the floor set: the ground and the deep floor) --
 if C is None or not _finite(C):
  return _unknown(structure, rung, C,
    "the finding's C is absent or not a finite number — the field side "
    "is uncomputable; no side is guessed (Law 171)")
 C = float(C)
 if C < VOID_GUARD:
  return _unknown(structure, rung, C,
    f"the finding's C {C:g} crosses the deep floor phi^-3 "
    f"({VOID_GUARD:.10f}) — no lawful reading exists below the "
    "never-zero floor set; unfloorable, spoken (Law 171)")
 # -- the witness's lane (the coupled baseline needs a coupling) ---------
 lane = _SOURCE_LANE.get(source)
 if lane is None or lane not in COUPLING:
  return _unknown(structure, rung, C,
    f"the witness {source!r} carries no declared coupling lane — the "
    "field side of that pairing is not built; no coupled baseline and "
    "no predicted side is invented (Law 171)")
 spec = COUPLING[lane]
 # -- the witness itself (availability -> the cohort mean) ---------------
 try:
  row = SOURCES[source](source, metric, structure)
 except Exception as exc: # a crashing witness is heard as absent, never
  return _unknown(structure, rung, C, # a crashed check
    f"the witness {source!r} could not testify: {exc} (Law 171)")
 if not row.get("available"):
  return _unknown(structure, rung, C,
    str(row.get("spoken") or
      f"the witness {source!r} is absent (Law 171)"))
 cohort_mean = row.get("cohort_mean")
 if cohort_mean is None or not _finite(cohort_mean):
  return _unknown(structure, rung, C,
    f"the witness {source!r} carries no computable cohort mean for "
    f"{metric!r} — the conventional side is uncomputable; the mean is "
    "never 0-filled (Law 171)")
 cohort_mean = float(cohort_mean)
 n = row.get("n")
 # -- the coupled baseline (the field side of the SAME cohort mean) -----
 coupled_baseline = couple(cohort_mean, spec.half_scale, spec.direction)
 # -- the value face (the finding's own read, else the witness's --------
 # declared representative read of the built table)
 value = conv.get("value")
 if value is None:
  value = row.get("value")
 if value is None or not _finite(value):
  return _unknown(structure, rung, C,
    f"the conventional value for {structure!r} is absent or not "
    "finite — the observed side is uncomputable (Law 171)")
 value = float(value)
 # -- the sides (ties make NO side-call — spoken, never guessed) --------
 c_side = _side(C, coupled_baseline)
 if c_side is None:
  return _unknown(structure, rung, C,
    f"the finding's C rests exactly AT the coupled baseline "
    f"({coupled_baseline:.10f}) — no side; spoken, never a guessed "
    "tie-break (Law 171)")
 observed = _side(value, cohort_mean)
 if observed is None:
  return _unknown(structure, rung, C,
    f"the conventional value reads exactly AT its cohort mean "
    f"({cohort_mean:.10g}) — no side; spoken, never a guessed "
    "tie-break (Law 171)")
 predicted = _predict(c_side, spec.direction)
 # -- the verdict --------------------------------------------------------
 dir_word = "rises with" if spec.direction > 0 else "falls with"
 dir_note = (f"the {lane} lane's declared direction "
   f"({spec.direction:+d}: C {dir_word} the "
   f"{spec.feature}) flips" if spec.direction < 0
   else f"the {lane} lane's declared direction "
   f"({spec.direction:+d}: C {dir_word} the {spec.feature}) keeps")
 if predicted == observed:
  agreement = "AGREE"
  spoken = (
   f"AGREE: the field's C {C:.6f} sits {c_side.replace('_cohort', '')} "
   f"the cohort coupled baseline {coupled_baseline:.10f} and {dir_note} "
   f"the side — predicting {predicted.replace('_', ' ')}; the witness "
   f"{source} reads {value:.6g} against its cohort mean "
   f"{cohort_mean:.6g} (n={n}), the same {observed.replace('_', ' ')}. "
   f"The bed's finding and the conventional instrument NAME THE SAME "
   f"STATE. " + (f"The finding declared expected_direction={expected!r}. "
     if expected is not None else "") + f"{declared_note}the declared "
   "coupling is [DECLARED], the cohort is [REAL] (computed from the "
   "built tables)")
 else:
  agreement = "UNCERTAIN"
  spoken = (
   f"UNCERTAIN: the field's C {C:.6f} sits "
   f"{c_side.replace('_cohort', '')} the cohort coupled baseline "
   f"{coupled_baseline:.10f}; {dir_note} the side — predicting "
   f"{predicted.replace('_', ' ')}. The witness {source} reads "
   f"{value:.6g} against its cohort mean {cohort_mean:.6g} (n={n}) — "
   f"the {observed.replace('_', ' ')} side. The two instruments "
   "DISAGREE: the finding is DOWNGRADED TO UNCERTAIN and flagged in "
   "the record — never dropped, never hidden. "
   + (f"the finding declared expected_direction={expected!r}"
     if expected is not None
     else "the finding declared no expected_direction") +
   (f", which the lane's own coupling direction "
    f"({spec.direction:+d}) contradicts — spoken"
    if expected is not None and expected != _predict(
      "above_cohort", spec.direction) else "")
   + f"; the declared coupling is [DECLARED], the cohort is [REAL] "
   "(computed from the built tables)")
 return {"structure": structure, "rung": rung, "C": C,
   "coupled_baseline": coupled_baseline, "cohort_mean": cohort_mean,
   "predicted_side": predicted, "observed_side": observed,
   "agreement": agreement, "spoken": spoken,
   "verdict": "[DECLARED]", "n": n, "source": source,
   "metric": metric, "conventional_value": value,
   "expected_direction": expected,
   "value_id": row.get("value_id"),
   "witness_spoken": row.get("spoken"),
   "lane": lane, "floor": COUPLED_FLOOR,
   "provenance": {
     "field_C": ("the finding's declared C (caller-supplied; the "
       "floor set respected: >= the deep floor phi^-3)"),
     "coupled_baseline": ("[REAL] cohort mean x [DECLARED] coupling "
       "map (datasets/coupling.py, Law 195/206)"),
     "cohort_mean": (f"[REAL] computed from the built {source} "
       "tables (the loaders' stamp-validated cache)"),
     "conventional_value": ("the finding's declared read, else the "
       "witness's declared leading-row read of the built table"),
   }}
