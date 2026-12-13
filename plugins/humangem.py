# plugins/humangem.py
# -*- coding: utf-8 -*-
"""The ANATOMY -> Human-GEM face (the plan's §2.4).

The mapping face: a PER-STRUCTURE settings table — which tissue extraction,
which gene set — and it writes the metabolic state in the shared format.

The settings' COMPARTMENT is drawn from the Human-GEM SBML's own compartments
(PROBED from the fetched v2.1.1 model: 9 compartments c/e/g/i/l/m/n/r/x, with
their names); the tissue-class -> compartment + gene-set scope assignment is
DECLARED.  The model's own counts (8,374 species / 12,748 reactions / 2,870
genes) are PROBED from the SBML.

The engine path is DUAL (probed this session): COBRApy 0.32.1 IS installed, so
the writer's PRIMARY path is ``cobra.io.read_sbml_model`` on the fetched SBML;
when COBRApy is absent the writer takes the documented FALLBACK — it PARSES the
fetched SBML itself (``xml.etree.ElementTree.iterparse``; the file is read from
the ZIP, never extracted into the campaign tree).  Either way the state is a
real read of the model's OWN LISTS (the compartment's species + the reactions
that touch it), never a typed constant.  The writer re-parses the written JSON
(the verification read-back).
"""
from __future__ import annotations

import importlib.util
import json
import zipfile
import xml.etree.ElementTree as ET

from plugins.externals import EXTERNALS
from plugins.sdk import Plugin, artifact_dir, register
from plugins.shared_state import engine_absent

#: The PROBED Human-GEM SBML compartments (id -> name), read from the fetched
#: v2.1.1 model (``model/Human-GEM.xml``).
HUMANGEM_COMPARTMENTS: dict[str, str] = {
    "c": "Cytosol", "e": "Extracellular", "g": "Golgi apparatus",
    "i": "Inner mitochondria", "l": "Lysosome", "m": "Mitochondria",
    "n": "Nucleus", "r": "Endoplasmic reticulum", "x": "Peroxisome",
}

#: The PROBED Human-GEM model counts (the SBML's own lists).
HUMANGEM_COUNTS: dict[str, int] = {
    "species": 8374, "reactions": 12748, "genes": 2870, "compartments": 9,
}

#: The SBML's entry inside the fetched ZIP.
_SBML_ENTRY = "Human-GEM-2.1.1/model/Human-GEM.xml"

#: The DECLARED per-tissue-class settings (the extraction compartment + the
#: gene-set scope).  The compartment ids are the probed SBML's own.
HUMANGEM_SETTINGS: dict[str, dict] = {
    "mineral": {"compartment": "c", "gene_set": "genome-scale"},
    "molecular": {"compartment": "c", "gene_set": "genome-scale"},
    "cell": {"compartment": "c", "gene_set": "genome-scale"},
    "rhythmic": {"compartment": "m", "gene_set": "genome-scale"},
    "immune": {"compartment": "c", "gene_set": "genome-scale"},
    "axonal": {"compartment": "m", "gene_set": "genome-scale"},
    "sensory": {"compartment": "e", "gene_set": "genome-scale"},
    "regenerative": {"compartment": "n", "gene_set": "genome-scale"},
    "fluid": {"compartment": "e", "gene_set": "genome-scale"},
    "whole": {"compartment": "c", "gene_set": "genome-scale"},
}

#: The parsed-model cache (the SBML is 51 MB; read it once per process).
_MODEL_CACHE: dict | None = None


def _externals_dir() -> str:
    """The directory holding the fetched externals (beside this module)."""
    from pathlib import Path
    return str(Path(__file__).resolve().parent.parent / "externals")


def parse_model() -> dict:
    """Parse the fetched Human-GEM model (compartments + the per-compartment
    species/reaction counts).

    COBRApy if it is installed (the plan's primary engine); otherwise the SBML
    is parsed directly (the plan's documented fallback).  The file is read from
    the ZIP (COBRApy's reader needs a path, so the fallback/COBRApy path
    extracts to the approved temp dir — never into the campaign tree).

    Raises ``ValueError`` when the SBML is absent/unreadable — the caller
    refuses as data, never inventing a model.
    """
    global _MODEL_CACHE
    if _MODEL_CACHE is not None:
        return _MODEL_CACHE
    if importlib.util.find_spec("cobra") is not None:
        _MODEL_CACHE = _parse_with_cobra()
    else:
        _MODEL_CACHE = _parse_with_sbml()
    return _MODEL_CACHE


def _file_crc32(path: str) -> int:
    """The file's CRC-32 (0 when it cannot be read)."""
    import zlib
    try:
        with open(path, "rb") as f:
            return int(zlib.crc32(f.read()))
    except OSError:
        return 0


def _sbml_temp_path() -> str:
    """The extracted SBML path (the approved temp dir; never the campaign).

    The file name carries the model VERSION, and a present extraction is
    verified against its CRC side-car (the ZIP entry's own CRC, stored when the
    file was extracted): the file's digest must match, so a same-size stale or
    partial extraction is re-extracted, never silently read.  A fresh
    extraction short-circuits the ZIP entirely (``os.path.exists`` on the file
    AND its side-car), so the archive is not opened on the happy path.
    """
    import os
    import tempfile
    src = os.path.join(_externals_dir(), "humangem-v2.1.1.zip")
    tmp = os.path.join(tempfile.gettempdir(),
                       f"Human-GEM-{EXTERNALS['humangem']['version']}.xml")
    crc_path = tmp + ".crc"
    if os.path.exists(tmp) and os.path.exists(crc_path):
        try:
            with open(crc_path, encoding="ascii") as f:
                expected = int(f.read().strip())
        except (OSError, ValueError):
            expected = None
        if expected is not None and _file_crc32(tmp) == expected:
            return tmp
    with zipfile.ZipFile(src) as zf:
        entry = zf.getinfo(_SBML_ENTRY)
        data = zf.read(_SBML_ENTRY)
    with open(tmp, "wb") as f:
        f.write(data)
    with open(crc_path, "w", encoding="ascii") as f:
        f.write(str(entry.CRC))
    return tmp


def _parse_with_cobra() -> dict:
    """The COBRApy read (the plan's primary engine)."""
    import cobra
    model = cobra.io.read_sbml_model(_sbml_temp_path())
    compartments = {str(c): str(n) for c, n in dict(model.compartments).items()}
    per_species: dict[str, int] = {}
    for met in model.metabolites:
        c = str(met.compartment)
        per_species[c] = per_species.get(c, 0) + 1
    per_reactions: dict[str, int] = {}
    for rxn in model.reactions:
        for c in {str(m.compartment) for m in rxn.metabolites}:
            per_reactions[c] = per_reactions.get(c, 0) + 1
    return {
        "compartments": compartments,
        "counts": {"species": len(model.metabolites),
                   "reactions": len(model.reactions),
                   "genes": len(model.genes),
                   "compartments": len(compartments)},
        "per_compartment_species": per_species,
        "per_compartment_reactions": per_reactions,
        "engine": f"COBRApy {cobra.__version__}",
    }


def _parse_with_sbml() -> dict:
    """The direct SBML parse (the plan's documented fallback; no COBRApy)."""
    import io
    import os
    path = os.path.join(_externals_dir(), "humangem-v2.1.1.zip")
    if not os.path.exists(path):
        raise ValueError(f"the Human-GEM SBML archive is absent ({path})")
    species_compartment: dict[str, str] = {}
    reaction_species: list[list[str]] = []
    compartments: dict[str, str] = {}
    n_reactions = 0
    n_genes = 0
    with zipfile.ZipFile(path) as zf:
        raw = zf.read(_SBML_ENTRY)
    cur_reaction: list[str] | None = None
    for event, el in ET.iterparse(io.BytesIO(raw), events=("start", "end")):
        tag = el.tag.split("}")[-1]
        if event == "start":
            if tag == "reaction":
                cur_reaction = []
            continue
        # end events
        if tag == "compartment":
            cid = el.get("id")
            if cid:
                compartments[cid] = el.get("name") or ""
        elif tag == "species":
            sid = el.get("id")
            if sid:
                species_compartment[sid] = el.get("compartment") or ""
        elif tag == "reaction":
            if cur_reaction is not None:
                reaction_species.append(cur_reaction)
            cur_reaction = None
            n_reactions += 1
        elif tag == "geneProduct":
            n_genes += 1
        elif tag == "speciesReference":
            sid = el.get("species")
            if sid and cur_reaction is not None:
                cur_reaction.append(sid)
        el.clear()
    per_compartment_species: dict[str, int] = {}
    for sid, comp in species_compartment.items():
        per_compartment_species[comp] = per_compartment_species.get(comp, 0) + 1
    per_compartment_reactions: dict[str, int] = {}
    for refs in reaction_species:
        comps = {species_compartment.get(s) for s in refs}
        comps.discard(None)
        for comp in comps:
            per_compartment_reactions[comp] = per_compartment_reactions.get(comp, 0) + 1
    _MODEL_CACHE = {
        "compartments": compartments,
        "counts": {"species": len(species_compartment), "reactions": n_reactions,
                   "genes": n_genes, "compartments": len(compartments)},
        "per_compartment_species": per_compartment_species,
        "per_compartment_reactions": per_compartment_reactions,
        "engine": "direct SBML parse (COBRApy absent)",
    }
    return _MODEL_CACHE


@register
class HumanGEMPlugin(Plugin):
    """The Human-GEM face: the per-structure settings table."""

    name = "humangem"
    engine_name = "Human-GEM"
    engine_version = EXTERNALS["humangem"]["version"]
    output_field = "humangem"
    #: The writer IS implemented (the SBML parse + the state export); the real
    #: branch is gated on a VERIFIED artefact.
    writer_implemented = True

    def mapping_face(self) -> dict:
        return {
            "plugin": self.name, "engine": self.engine_name,
            "engine_version": self.engine_version,
            "compartments": dict(HUMANGEM_COMPARTMENTS),
            "counts": dict(HUMANGEM_COUNTS),
            "settings_by_tissue_class": {
                k: dict(v) for k, v in HUMANGEM_SETTINGS.items()},
            "source": EXTERNALS["humangem"]["path"],
            "source_sha256": EXTERNALS["humangem"]["sha256"],
            "grade": ("[READBACK] the compartments + counts are read from the "
                      "fetched SBML; the tissue->settings assignment is "
                      "[DECLARED]"),
        }

    def engine_probe(self) -> dict:
        cobra = importlib.util.find_spec("cobra") is not None
        return {"cobra": cobra,
                "solver": ("COBRApy present — the writer reads the model with "
                           "it" if cobra else
                           "COBRApy absent — the writer parses the SBML "
                           "directly (the plan's documented fallback)"),
                "source": EXTERNALS["humangem"]["path"],
                "source_sha256": EXTERNALS["humangem"]["sha256"],
                "writer_implemented": self.writer_implemented}

    def writer_dependencies_present(self) -> bool:
        """The writer's real dependency: the fetched Human-GEM SBML archive."""
        import os
        return os.path.exists(os.path.join(_externals_dir(),
                                           "humangem-v2.1.1.zip"))

    def write_artifact(self, state) -> dict:
        """The real writer: the SBML parse -> the metabolic state JSON, re-read
        (the verification).  Never a fake state."""
        settings = HUMANGEM_SETTINGS.get(state.tissue_class)
        if settings is None:
            return engine_absent(
                f"{self.engine_name} {self.engine_version}",
                f"the tissue class {state.tissue_class!r} has no declared "
                f"Human-GEM settings — no metabolic state was written",
                tissue_class=state.tissue_class)
        try:
            model = parse_model()
        except Exception as exc:  # noqa: BLE001 - the failure is spoken as data
            return engine_absent(
                f"{self.engine_name} {self.engine_version}",
                f"the Human-GEM SBML parse failed: {exc} — no metabolic state "
                f"was written (never a fake state)",
                settings=settings)
        comp = settings["compartment"]
        if comp not in model["compartments"]:
            return engine_absent(
                f"{self.engine_name} {self.engine_version}",
                f"the declared compartment {comp!r} is not in the parsed SBML "
                f"({sorted(model['compartments'])}) — the face refuses as data",
                settings=settings)
        try:
            out_dir = artifact_dir(state.structure)
            out_dir.mkdir(parents=True, exist_ok=True)
            path = out_dir / f"{state.structure}_metabolic.json"
            payload = {
                "structure": state.structure, "concept_id": state.concept_id,
                "tissue_class": state.tissue_class,
                "engine": f"{self.engine_name} {self.engine_version}",
                "settings": dict(settings),
                "compartment_name": model["compartments"][comp],
                "model": {
                    "id": "HumanGEM", "version": self.engine_version,
                    "species": model["counts"]["species"],
                    "reactions": model["counts"]["reactions"],
                    "genes": model["counts"]["genes"],
                    "compartments": model["counts"]["compartments"],
                    "parser": model.get("engine"),
                },
                "state": {
                    "compartment": comp,
                    "compartment_species": model["per_compartment_species"].get(comp, 0),
                    "compartment_reactions": model["per_compartment_reactions"].get(comp, 0),
                    "gene_set": settings["gene_set"],
                    "source": "the parsed Human-GEM SBML (the model's own lists)",
                },
            }
            path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        except Exception as exc:  # noqa: BLE001 - the write is spoken as data
            # a partial JSON can already be on disk (the writer streams), so the
            # refusal must SPEAK it — never a false "no artifact was written".
            written = [str(p) for p in (path,) if p.is_file()]
            return engine_absent(
                f"{self.engine_name} {self.engine_version}",
                f"the metabolic-state write failed: {exc} — no VERIFIED "
                f"artifact; partial files: {', '.join(written) or 'none'} "
                f"(never a fake state)",
                settings=settings, partial_paths=written)
        # the VERIFICATION read-back (the gate)
        try:
            back = json.loads(path.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            return engine_absent(
                f"{self.engine_name} {self.engine_version}",
                f"the written metabolic state failed its read-back: {exc} — "
                f"the face refuses as data",
                path=str(path))
        if back.get("settings") != settings:
            return engine_absent(
                f"{self.engine_name} {self.engine_version}",
                f"the read-back settings {back.get('settings')!r} are not the "
                f"declared {settings!r} — the face refuses as data",
                path=str(path))
        if back.get("state", {}).get("compartment") != comp:
            return engine_absent(
                f"{self.engine_name} {self.engine_version}",
                f"the read-back compartment {back.get('state', {}).get('compartment')!r}"
                f" is not {comp!r} — the face refuses as data",
                path=str(path))
        if back.get("model", {}).get("species") != model["counts"]["species"]:
            return engine_absent(
                f"{self.engine_name} {self.engine_version}",
                f"the read-back species count does not match the parsed model "
                f"— the face refuses as data",
                path=str(path))
        return {
            "verified": True, "kind": "metabolic-json", "path": str(path),
            "settings": dict(settings),
            "compartment_name": payload["compartment_name"],
            "counts": dict(model["counts"]),
            "state": dict(payload["state"]),
        }

    def run_engine(self, state) -> dict:
        settings = HUMANGEM_SETTINGS.get(state.tissue_class)
        if not self.engine_available():
            return engine_absent(
                f"{self.engine_name} {self.engine_version}",
                "the Human-GEM writer's dependency (the fetched SBML) is absent "
                "— no metabolic state can be written (never a fake state)",
                settings=settings,
                compartment=(HUMANGEM_COMPARTMENTS.get(settings["compartment"])
                             if settings else None),
                counts=dict(HUMANGEM_COUNTS))
        # the real branch is GATED on a real, VERIFIED artefact
        artifact = self.write_artifact(state)
        if not artifact.get("verified"):
            return engine_absent(
                f"{self.engine_name} {self.engine_version}",
                "the Human-GEM writer wrote no VERIFIED metabolic state — the "
                "face refuses as data (never a fake ok)",
                settings=settings,
                compartment=(HUMANGEM_COMPARTMENTS.get(settings["compartment"])
                             if settings else None),
                counts=dict(HUMANGEM_COUNTS),
                writer_probe=artifact)
        return {
            "ok": True, "refused": False,
            "engine": f"{self.engine_name} {self.engine_version}",
            "settings": settings,
            "counts": dict(model_counts_safe()),
            "artifact": artifact,
            "solver": self.engine_probe()["solver"],
            "grade": ("[READBACK] the settings are the declared table over the "
                      "probed SBML compartments; [READBACK] the metabolic state "
                      "is parsed from the fetched SBML and the artefact is "
                      "written + re-read"),
        }


def model_counts_safe() -> dict:
    """The parsed model counts (or the probed constants when unparsed)."""
    try:
        return dict(parse_model()["counts"])
    except Exception:  # noqa: BLE001 - the probed constants are the fallback
        return dict(HUMANGEM_COUNTS)
