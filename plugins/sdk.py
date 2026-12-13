# plugins/sdk.py
# -*- coding: utf-8 -*-
"""The PLUGIN SDK — the base + the registry + the four faces' composition.

The plan's §2 rule: the anatomy is BodyParts3D; each plugin is a *mapping + a
writer*.  The SDK builds ONE :class:`~plugins.shared_state.SharedState` from
the atlas's own archive and lets each registered face fill its engine field.

The base :class:`Plugin` carries NO engine: its ``run_engine`` returns the
sealed ``R2_PLUGIN_ENGINE_ABSENT`` refusal (never a fake result).  A face that
can run its engine returns a real output; a face that cannot returns the
sealed refusal.  Both are data.
"""
from __future__ import annotations

import copy
from dataclasses import replace
from pathlib import Path

from phibed import PHI_INV
from plugins.shared_state import (
    ENGINE_FIELDS,
    SharedState,
    build_shared_state,
    engine_absent,
    validate_shared_state,
)

#: The registry (the face name -> the plugin class).
_REGISTRY: dict[str, type["Plugin"]] = {}
_LOADED = False


def artifact_dir(structure: str) -> Path:
    """The face's artifact directory: ``plugins/out/<structure>/``.

    The artifacts are RUNTIME outputs (regenerable; the controller owns git) —
    the receipt's verification is the read-back, not the file's presence in a
    commit.  The structure name is the atlas's own display name, sanitised to a
    single path segment (never a path traversal).
    """
    slug = (str(structure).strip().replace("/", "_").replace("\\", "_")
            .replace("..", "_"))
    return Path(__file__).resolve().parent / "out" / slug


def _ensure_loaded() -> None:
    """Import the four faces (they self-register on import)."""
    global _LOADED
    if _LOADED:
        return
    from plugins import febio, humangem, opensim, physicell  # noqa: F401
    _LOADED = True


class Plugin:
    """The plugin base: a mapping face + an engine writer.

    ``run(structure) -> SharedState`` is the contract.  The base carries no
    engine, so ``run_engine`` returns the sealed refusal — the honest default.
    """

    #: The face's registry name (the shared state's field name).
    name = "base"
    #: The engine's human name (the refusal's identity).
    engine_name = "base"
    #: The engine's version (the probed identity; "absent" on the base).
    engine_version = "absent"
    #: The shared-state field this face writes (None on the abstract base: the
    #: base carries no engine and writes no field).
    output_field: str | None = None
    #: Whether this face's artifact writer is implemented.  The base: no
    #: writer.  The real branch of ``run_engine`` is gated on a VERIFIED
    #: artifact, so this flag alone can never ship a fake ``ok``.
    writer_implemented = False

    def mapping_face(self) -> dict:
        """The REAL mapping face (the probed table/plan).  The base: none."""
        return {"plugin": self.name, "engine": self.engine_name,
                "engine_version": self.engine_version}

    def engine_probe(self) -> dict:
        """The environment probe (the real facts; the base: nothing)."""
        return {}

    def engine_available(self) -> bool:
        """Whether this face can produce its engine artifact NOW.

        The P2 semantics (the watch-item's one semantics): the plugin's output
        is the WRITER's artifact, so availability is the writer's — the static
        :attr:`writer_implemented` flag AND the writer's runtime dependencies.
        The solver binary is a SEPARATE probe (:meth:`engine_probe`); a
        source-only solver does not refuse the writer's real artifact.  The
        base carries no writer, so it is never available.
        """
        return self.writer_implemented and self.writer_dependencies_present()

    def writer_dependencies_present(self) -> bool:
        """The writer's runtime dependencies (the base: none — never available)."""
        return False

    def run_engine(self, state: SharedState) -> dict:
        """The engine's real output, or the sealed refusal.  The base: absent."""
        return engine_absent(
            self.engine_name,
            f"the {self.name} plugin's base class carries no engine — the "
            f"output is a SEALED REFUSAL, never a fabricated result (Law 171)")

    def write_artifact(self, state: SharedState) -> dict:
        """The writer's real artifact envelope (path + verification).

        The real branch of ``run_engine`` is gated on this returning a
        VERIFIED artifact (``{"verified": True, ...}``); a face can never
        claim ``ok`` without a real, written, verified file.  The base carries
        no writer, so it returns the sealed refusal — the honest default.
        """
        return engine_absent(
            self.engine_name,
            f"the {self.name} plugin's writer is not implemented — no "
            f"artifact was written or verified (the real branch is gated on a "
            f"verified artifact, Law 171)")

    def apply(self, state: SharedState) -> SharedState:
        """Return a NEW record with this face's engine field filled.

        The engine fields are deep-copied, so the new record shares NO mutable
        dict with the old one — the frozen record's seal is real (an edit to
        one record's engine output cannot reach another's).  The abstract base
        writes no field, so it returns the record unchanged.
        """
        if self.output_field is None:
            return state
        out = self.run_engine(state)
        engine = {field: copy.deepcopy(getattr(state, field))
                  for field in ENGINE_FIELDS}
        engine[self.output_field] = copy.deepcopy(out)
        return replace(state, **engine)

    def run(self, structure: str):
        """``run(structure) -> SharedState`` (or the atlas's sealed refusal)."""
        built = build_shared_state(structure)
        if isinstance(built, dict):
            return built
        return self.apply(built)


def register(plugin_cls: type["Plugin"]) -> type["Plugin"]:
    """Register a face (the class decorator)."""
    _REGISTRY[plugin_cls.name] = plugin_cls
    return plugin_cls


def registry() -> tuple["Plugin", ...]:
    """The registered faces, ordered by name (deterministic)."""
    _ensure_loaded()
    return tuple(_REGISTRY[key]() for key in sorted(_REGISTRY))


def run_all(structure: str):
    """Compose ONE record: the atlas's anatomy + all four faces' outputs."""
    built = build_shared_state(structure)
    if isinstance(built, dict):
        return built
    state = built
    for plugin in registry():
        state = plugin.apply(state)
    return state


def round_trip_receipt(structure: str) -> dict:
    """The round-trip PROOF receipt (deterministic, sealed, schema-guarded).

    Runs the structure through the SDK TWICE and asserts the two records are
    equal (the determinism the plan's rule requires); the receipt carries the
    schema guard's verdict and the four faces' outputs.
    """
    first = run_all(structure)
    second = run_all(structure)
    deterministic = first == second
    if isinstance(first, dict):
        return {"ok": False, "refused": True, "structure": structure,
                "refusal": first, "schema_ok": False, "problems": [],
                "engine_fields": {}, "floor": PHI_INV,
                "deterministic": deterministic}
    guard = validate_shared_state(first)
    verified = {field: bool(getattr(first, field).get("artifact", {})
                             .get("verified"))
                for field in ENGINE_FIELDS}
    return {
        "ok": True, "refused": False, "structure": first.structure,
        "concept_id": first.concept_id, "schema": first.schema,
        "schema_ok": guard["ok"], "problems": guard["problems"],
        "engine_fields": {field: getattr(first, field)
                          for field in ENGINE_FIELDS},
        "verified": verified,
        "floor": PHI_INV, "deterministic": deterministic,
    }
