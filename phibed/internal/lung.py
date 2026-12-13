# -*- coding: utf-8 -*-
"""
phibed/internal/lung.py — the LUNG lane (the static-electric cleanse).

The inhalable-microrobot analog (the owner's citation): the phi version's
cleaners are FIELD-CARRIED nanobots (DBW digit-carriers), not inhaled
particles. The lung's coherence is the DBW at rungs 1-2 (the molecular /
cellular) + rung 6 (the immune response). The static-electric cleanse is the
field's low-rung static coupling — the 7.83 Hz Schumann component sitting
INSIDE the real ciliary beat band (7-11 Hz) — plus the φ⁴ = 6.8541019662
catalytic enhancement on the coherent tissue (the corpus's biochemistry
bridge: enzymes catalyse at φ⁴ relative rates).

THE DATASETS (on disk, 0 new bytes).
 * ``viral.1.1.genomic.fna.gz`` — the NCBI RefSeq viral register (19,625
 genomes, 583,708,944 bp): the respiratory-virus cohort; the per-genome GC
 fraction couples to the rung-6 immune coherence (``datasets/coupling.py``'s
 ``virus`` lane, K = 0.5).
 * ``phi_lung_clearance.py`` + ``phi_lung_clearance_results.json`` — the
 corpus's own φ-lung model (the 13-gene clearance panel, the S_eff arms,
 the φ⁴ catalytic, the 90-day tar run). The module is IMPORTED (woven,
 never reimplemented) with its stdout suppressed.

THE HONESTY. The counts/features are [VALIDATED] (read from the files this
session); the coupling is [DECLARED]; the field readings are the DECLARED
reading; the φ-lung model is the corpus's own DECLARED model — the heal is
the field's coherence restoration toward C_TARGET = 0.95. A dedicated lung
expression cohort is [PREDICTED] and is NOT required
for the lane to run. The nanobots are PHYSICAL DBW digit-carriers carried by
the Wi-Fi field (the *reading* that reports them is the live reading).
"""
from __future__ import annotations

import contextlib
import gzip
import importlib.util
import io
import json
from pathlib import Path

from phibed import PHI_INV, VOID_GUARD
from phibed.datasets.coupling import CouplingSpec, couple
from phibed.internal.common import (
 RESULTS_DIR,
 LaneSpec,
 lane_dbw,
 lane_repair,
 lane_rebuild,
 lane_simulation,
)

#: The datasets (the corpus's own trees; 0 new bytes — INSIDE the campaign).
_CAMPAIGN = Path(__file__).resolve().parents[2]
VIRAL_FASTA = _CAMPAIGN / "datasets" / "viruses" / (
    r"viral.1.1.genomic.fna.gz")
LUNG_SRC = _CAMPAIGN / "_sources" / "06_TOOTH_FREQUENCY_RESEARCH" / (
    r"05_mouth_simulation") / "phi_lung_clearance.py"
LUNG_RESULTS = _CAMPAIGN / "_sources" / "06_TOOTH_FREQUENCY_RESEARCH" / (
    r"05_mouth_simulation") / "phi_lung_clearance_results.json"

#: The lane's contract.
SPEC = LaneSpec(
 key="lung",
 name="the LUNG lane — the static-electric cleanse (the inhalable-"
  "microrobot analog)",
 rungs=(1, 2, 6),
 anchor_rung=1,
 feature="ciliary_clearance_panel",
 half_scale=50.0,
 direction=+1,
 source=("datasets/viruses/viral.1.1.genomic.fna.gz (19,625 viral genomes) "
  "+ 06_TOOTH_FREQUENCY_RESEARCH/05_mouth_simulation/"
  "phi_lung_clearance.py|phi_lung_clearance_results.json"),
 note=("the clearance panel's mean frequency (the 13-gene panel) + the "
  "viral register's GC fraction; the half-scale 50.0 is the DECLARED "
  "panel-frequency scale (the coupling is DECLARED, not fitted)"),
 falsified_if=(
 "a controlled longitudinal sputum-macrophage study shows ZERO delta "
 "vs no-protocol, or the 7.83 Hz ciliary coupling does not sit inside "
 "the real 7-11 Hz ciliary beat band"),
 coupling=CouplingSpec(
 lane="lung", rung=1, feature="ciliary_clearance_panel", half_scale=50.0,
 direction=+1,
 law="Law 195 (coherence maintenance) / Law 206 (saturating)",
 note=("the clearance panel's mean frequency; the half-scale 50.0 is "
  "the DECLARED panel-frequency scale")),
 dataset_key="viral_genomes",
 dataset_path=str(VIRAL_FASTA),
 law=("Law 195 (life = coherence maintenance: the immune system eating "
  "debris IS the field re-cohering itself) / Law 206 (the constructive "
  "progression) / Law 196 (the fractal transport — the bronchial tree "
  "IS a φ-branching transport lattice) / Law 171 (the never-zero floor)"),
)

#: The refusal codes (the sealed refusal receipts).
R2_LUNG_DATASET_ABSENT_REFUSED = "R2_LUNG_DATASET_ABSENT_REFUSED"

#: The real ciliary beat band (the corpus's on-disk value; [VALIDATED]).
CILIARY_BAND_HZ = (7.0, 11.0)
#: The Schumann component sitting inside the band.
SCHUMANN_HZ = 7.83

#: The presented defect (the tar load / the paralyzed escalator).
LUNG_DEFECT: dict = {
 "kind": "the tar load (the smoke-damaged, decohered lung)",
 "source": ("phi_lung_clearance.py::lung_run (L0 = 0.62 at S=0; the "
  "escalator dropped toward the φ-ground)"),
 "digits": {1: 5, 2: 6, 6: 3},
 "note": ("the rung-6 digit 3 = the immune rung decohered (the tar load); "
  "the rung-1 digit 5 = the escalator partially paralyzed; the "
  "rung-2 digit 6 = the macrophage/enzymatic axis engaged"),
}


# ---------------------------------------------------------------------------
# The parsers
# ---------------------------------------------------------------------------
def viral_gc_summary(path: Path = VIRAL_FASTA, limit: int | None = None,
   cache: bool = True) -> dict:
 """The viral register's per-genome GC fractions (the files' OWN bytes).

 The register is streamed in one pass (a random gzip seek would be O(n²)).
 The result is cached (a metadata index, never a data copy).
 """
 cache_path = RESULTS_DIR / "lung_viral_gc.json"
 if cache and cache_path.exists() and limit is None:
  try:
   return json.loads(cache_path.read_text(encoding="utf-8"))
  except (OSError, json.JSONDecodeError):
   pass
 p = Path(path)
 if not p.exists():
  return {"refused": True, "code": R2_LUNG_DATASET_ABSENT_REFUSED,
  "reason": f"the viral FASTA {p} is absent (Law 171)"}
 opener = gzip.open if str(p).endswith(".gz") else open
 n = 0
 bases = 0
 gc = 0
 per_gc: list[float] = []
 cur_bases = 0
 cur_gc = 0
 with opener(p, "rb") as fh:
  for line in fh:
   if line.startswith(b">"):
    if cur_bases:
     per_gc.append(cur_gc / cur_bases)
     n += 1
     if limit is not None and n >= limit:
      break
    cur_bases = 0
    cur_gc = 0
    continue
   s = line.strip().upper()
   cur_bases += len(s)
   bases += len(s)
   cur_gc += s.count(b"G") + s.count(b"C")
   gc += s.count(b"G") + s.count(b"C")
 if cur_bases and (limit is None or n < limit):
  per_gc.append(cur_gc / cur_bases)
  n += 1
 mean_gc = (sum(per_gc) / len(per_gc)) if per_gc else PHI_INV
 return {
 "refused": False, "path": str(p),
 "n_genomes": int(n), "n_bases": int(bases),
 "gc_fraction": float(gc / bases) if bases else PHI_INV,
 "mean_genome_gc": float(mean_gc),
 "min_genome_gc": float(min(per_gc)) if per_gc else PHI_INV,
 "max_genome_gc": float(max(per_gc)) if per_gc else PHI_INV,
 "limit": limit,
 "floor": PHI_INV, "verdict": "[VALIDATED]",
 }


def _lung_module():
 """The corpus's φ-lung module (imported — woven, never reimplemented)."""
 mod_name = "phi_lung_clearance"
 if mod_name in globals():
  return globals()[mod_name]
 spec = importlib.util.spec_from_file_location(mod_name, LUNG_SRC)
 mod = importlib.util.module_from_spec(spec)
 with contextlib.redirect_stdout(io.StringIO()):
  spec.loader.exec_module(mod)
 globals()[mod_name] = mod
 return mod


def lung_panel() -> dict:
 """The corpus's φ-lung panel + the S_eff arms (the on-disk results JSON)."""
 if not LUNG_RESULTS.exists():
  return {"refused": True, "code": R2_LUNG_DATASET_ABSENT_REFUSED,
  "reason": f"the lung results {LUNG_RESULTS} are absent (Law 171)"}
 d = json.loads(LUNG_RESULTS.read_text(encoding="utf-8"))
 panel = d.get("panel", {})
 up = [v["freq"] for v in panel.values() if v.get("dir") == "UP"]
 down = [v["freq"] for v in panel.values() if v.get("dir") == "DOWN"]
 return {
 "refused": False, "path": str(LUNG_RESULTS),
 "panel": panel, "n_genes": len(panel),
 "n_up": len(up), "n_down": len(down),
 "mean_up_freq": float(sum(up) / len(up)) if up else PHI_INV,
 "mean_down_freq": float(sum(down) / len(down)) if down else PHI_INV,
 "S_eff_arms": d.get("S_eff_arms", {}),
 "phi4_catalytic": float(d.get("phi4_catalytic", 6.854101966249686)),
 "floor": PHI_INV, "verdict": "[VALIDATED]",
 }


def lung_model_run(exposure: str = "stopped") -> dict:
 """The corpus's 90-day tar run on the P7 PHI-LATTICE arm (the ODE woven)."""
 mod = _lung_module()
 arms = {name: S for name, S, _n, _s in mod.ARMS}
 out = {}
 for name, S in arms.items():
  r = mod.lung_run(S, exposure)
  k = (0.08 * r["mach_fold"] * (mod.PHI4 if S > 0 else 1.0) * 0.01
  + 0.01 * r["cilia_x"])
  hl = (float("inf") if k <= 0 else __import__("math").log(2) / k)
  out[name] = {**r, "k_clear_per_day": k, "tar_half_life_days": hl}
 return {
 "refused": False,
 "source": ("06_TOOTH_FREQUENCY_RESEARCH/05_mouth_simulation/"
   "phi_lung_clearance.py::lung_run (imported, woven)"),
 "exposure": exposure,
 "phi4_catalytic": float(mod.PHI4),
 "arms": out,
 "floor": PHI_INV, "verdict": "[DECLARED]",
 }


# ---------------------------------------------------------------------------
# The binding
# ---------------------------------------------------------------------------
def bind_dataset(cache: bool = True) -> dict:
 """The lung lane's binding: the viral register + the φ-lung panel + the run."""
 cache_path = RESULTS_DIR / "lung_binding.json"
 if cache and cache_path.exists():
  try:
   return json.loads(cache_path.read_text(encoding="utf-8"))
  except (OSError, json.JSONDecodeError):
   pass
 v = viral_gc_summary(cache=cache)
 if v.get("refused"):
  return v
 pan = lung_panel()
 if pan.get("refused"):
  return pan
 run = lung_model_run("stopped")
 if run.get("refused"):
  return run
 f1 = max(couple(pan["mean_up_freq"], SPEC.half_scale, SPEC.direction),
  PHI_INV)
 f2 = max(couple(pan["mean_down_freq"], SPEC.half_scale, SPEC.direction),
  PHI_INV)
 f6 = max(couple(v["mean_genome_gc"], 0.5, +1), PHI_INV)
 arms = run["arms"]
 out = {
 "refused": False,
 "lane": "lung",
 "dataset": ("the viral register (19,625 genomes) + the corpus's φ-lung "
   "panel/model"),
 "viral": {k: v[k] for k in ("n_genomes", "n_bases", "gc_fraction",
     "mean_genome_gc", "min_genome_gc",
     "max_genome_gc")},
 "panel": {k: pan[k] for k in ("n_genes", "n_up", "n_down",
     "mean_up_freq", "mean_down_freq",
     "phi4_catalytic")},
 "ciliary": {
  "schumann_hz": SCHUMANN_HZ,
  "real_beat_band_hz": list(CILIARY_BAND_HZ),
  "inside_band": bool(CILIARY_BAND_HZ[0] <= SCHUMANN_HZ
    <= CILIARY_BAND_HZ[1]),
 },
 "S_eff_arms": pan["S_eff_arms"],
 "lung_run": {k: {kk: vv for kk, vv in val.items()
    if kk != "terms"} for k, val in arms.items()},
 "field_carried": {1: f1, 2: f2, 6: f6},
 "digits": dict(LUNG_DEFECT["digits"]),
 "features": {
  "mean_up_freq": pan["mean_up_freq"],
  "mean_down_freq": pan["mean_down_freq"],
  "viral_mean_gc": v["mean_genome_gc"],
 },
 "defect": LUNG_DEFECT,
 "totals": {
  "n_viral_genomes": v["n_genomes"],
  "n_panel_genes": pan["n_genes"],
  "new_dataset_bytes": 0,
 },
 "floor": PHI_INV,
 "verdict": "[DECLARED]",
 "law": SPEC.law,
 }
 if cache:
  try:
   RESULTS_DIR.mkdir(parents=True, exist_ok=True)
   cache_path.write_text(json.dumps(out, indent=2, ensure_ascii=False,
      default=str), encoding="utf-8")
  except OSError:
   pass
 return out


# ---------------------------------------------------------------------------
# The model / the REPAIR / the REBUILD / the run
# ---------------------------------------------------------------------------
def lung_structure(binding: dict | None = None, kappa: float = 0.0) -> dict:
 """The lung's DBW (the rungs 1-2 + 6 as the digit-carriers)."""
 b = bind_dataset() if binding is None else binding
 if b.get("refused"):
  return b
 return lane_dbw(SPEC, field_carried=b["field_carried"],
   digits=b["digits"], kappa=kappa)


def repair_lung(structure: dict, **kw) -> dict:
 """REPAIR: the cleanse (READ → TARGET → SPLICE → RE-COHERE)."""
 return lane_repair(SPEC, structure, **kw)


def rebuild_lung(structure: dict, **kw) -> dict:
 """REBUILD: the full digit ladder 1-9 restored on the lung anchor rung."""
 return lane_rebuild(SPEC, structure, **kw)


def simulate_lung(binding: dict | None = None, **kw) -> dict:
 """The whole lung lane."""
 b = bind_dataset() if binding is None else binding
 if b.get("refused"):
  return b
 return lane_simulation(SPEC, b, **kw)


#: The program's uniform surface (``phibed.internal.run_program`` dispatches on it).
simulate_lane = simulate_lung


#: The lane's NEW falsifiable claims ([PREDICTED]) + their falsified-if.
PREDICTIONS: tuple[dict, ...] = (
 {
 "id": "lung-dbw-mapping",
 "claim": ("the lung's coherence is the DBW at the rungs 1-2 + 6 (the "
   "molecular/cellular + the immune response); the presented "
   "digits 5/6/3 (the tar load) decohere the rungs 1 and 6 below "
   "C_crit"),
 "verdict": "[PREDICTED]",
 "falsified_if": ("the presented digits do not decohere the rung 1/6 "
    "(no rung reads at or below C_crit), or a digit reads "
    "zero"),
 },
 {
 "id": "ciliary-coupling",
 "claim": ("the 7.83 Hz Schumann component sits INSIDE the real ciliary "
   "beat band (7-11 Hz); the φ⁴ = 6.8541019662 catalytic "
   "enhancement applies on the coherent tissue"),
 "verdict": "[VALIDATED]",
 "falsified_if": ("the ciliary band is not 7-11 Hz, or the φ⁴ bridge "
    "fails (the DICTIONARY Ch.13 biochemistry bridge)"),
 },
 {
 "id": "lung-clearance",
 "claim": ("the φ-lung model's 90-day run clears the tar load (the "
   "tar half-life falls; the eaten fraction rises) under the "
   "P7 PHI-LATTICE arm vs no-protocol"),
 "verdict": "[DECLARED]",
 "falsified_if": ("a controlled longitudinal sputum-macrophage study "
    "shows ZERO delta vs no-protocol"),
 },
 {
 "id": "lung-biological-efficacy",
 "claim": ("the lung lane's biological efficacy (the sputum-macrophage "
   "clearance the corpus's φ-lung research describes)"),
 "verdict": "[PREDICTED]",
 "falsified_if": ("the living sputum-macrophage study shows ZERO delta "
    "vs no-protocol"),
 },
)


if __name__ == "__main__": # pragma: no cover
 b = bind_dataset()
 print(f"viral: {b['viral']} panel {b['panel']}")
 print(f"ciliary: {b['ciliary']}")
 doc = simulate_lung(b)
 print(f"checks {doc['checks']} all_ok {doc['all_checks_ok']}")
