# phibed/connectivity.py
# -*- coding: utf-8 -*-
"""Machine-checked connection matrix over the corpus map (``graphify-out/``).

LC-16 — "Connectivity not machine-checked (graph exists, nothing asserts the
edges)" — closes HERE.  The graph stores the campaign's wiring as an
undirected multigraph (``nodes`` + ``links``, snake_case node ids); this
module asks it, every run, whether the bonds the plan requires are actually
present.  Pass semantics (field-doctor-review P1): a pass means the REPORT
agrees with the graph's current state — the instrument speaks absence loudly
(Law 171: never a silent failure, never an invented edge), and the caller
decides whether an absence is a found gap or a regression.

Verdict: DECLARED.  The pairs are supplied by the CALLER (the test suite, a
later CLI face, a report face) — nothing here hardcodes node ids from
memory.  The graph is loaded ONCE per (resolved path, mtime, size); a
re-load happens whenever the map mutates on disk.

Failure is returned AS DATA through :func:`audit` (``graph_error`` dict) so
a future CI run without the graph file — or handed a hostile ``graph=``
locator (``None``, an ``int``, an embedded-null path) — degrades to an
honest structured report — never an uncaught crash buried in a traceback.
Direct misuse of :func:`missing_edges` on an unreadable graph or unusable
locator raises :class:`GraphUnavailable` (the typed, loud face of the same
honesty).
"""
from __future__ import annotations

import io
import json
from pathlib import Path
from typing import Dict, Iterable, List, Sequence, Tuple

# Anchored to this file's LOCATION, not the process CWD: the default
# resolves identically whether pytest runs from the campaign root or from
# anywhere else (CI-future).  An explicit graph= override still wins.
DEFAULT_GRAPH = str(Path(__file__).resolve().parents[1] / "graphify-out" / "graph.json")

Pair = Tuple[str, str]
NodeLocator = Sequence[str]

# One refresh of the parse per graph revision, process-lifetime.  Keyed by
# resolved path; each entry keeps the stat fingerprint its payload was parsed
# under, so an mtime/size change forces a fresh parse (map mutated on disk).
_GRAPH_CACHE: Dict[str, Tuple[Tuple[int, int], Tuple[int, List[Pair]]]] = {}


class GraphUnavailable(RuntimeError):
    """The graph cannot be consulted — its absence/shape IS the finding.

    Attributes:
        kind: one of ``file_not_found`` | ``malformed_json`` |
            ``malformed_schema`` | ``bad_request`` (the ``graph=`` locator
            itself is unusable — wrong type, or unresolvable, e.g. an
            embedded-null path).
        detail: the plain-language reason, naming the underlying cause.
    """

    def __init__(self, kind: str, detail: str) -> None:
        super().__init__(f"{kind}: {detail}")
        self.kind = kind
        self.detail = detail


def _stat_fingerprint(path: Path) -> Tuple[int, int]:
    try:
        stat = path.stat()
    except (OSError, ValueError) as exc:
        # OSError: absent/permission-denied/unreachable.  ValueError: a
        # malformed path the OS refuses wholesale (defence-in-depth; on
        # Windows/Py3.11 an embedded null usually fires earlier, inside
        # resolve() — guarded in _load_graph).
        raise GraphUnavailable("file_not_found", f"no graph at {path}: {exc}") from exc
    return (stat.st_mtime_ns, stat.st_size)


def _parse_graph(path: Path) -> Tuple[int, List[Pair]]:
    """Parse ``graph.json`` into ``(n_nodes, links)`` or speak precisely why not.

    ``links`` is a tuple of lowercase ``(source, target)`` pairs — the only
    thing the substring matcher needs.  Encoding: UTF-8, always; matching
    keys on ids, never on non-ASCII labels.

    Key liberality, spoken not silent: a bare ``edges`` list binds ONLY when
    the ``links`` key is absent (legacy alias — ``dict.get`` defaults fire on
    missing keys, so ``{"links": None, "edges": [...]}`` is reported as
    ``malformed_schema``, not salvaged); a graph carrying BOTH keys takes
    ``links`` and drops ``edges`` without notice.
    """
    try:
        with io.open(str(path), "r", encoding="utf-8") as handle:
            payload = json.load(handle)
    except FileNotFoundError as exc:
        raise GraphUnavailable("file_not_found", f"no graph at {path}") from exc
    except OSError as exc:
        raise GraphUnavailable("file_not_found", f"graph unreadable at {path}: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise GraphUnavailable("malformed_json", f"{path}: not valid JSON ({exc})") from exc
    except UnicodeDecodeError as exc:
        # a binary/truncated graph (e.g. a .zip renamed .json, a UTF-16
        # leftover) is a MALFORMED map, not a crash — probed 2026-11-30:
        # the decode error escaped the audit face as a bare
        # UnicodeDecodeError; it is folded here into the same spoken kind.
        raise GraphUnavailable(
            "malformed_json", f"{path}: not decodable as UTF-8 ({exc})") from exc

    if not isinstance(payload, dict):
        raise GraphUnavailable("malformed_schema", f"{path}: top-level JSON object expected")

    nodes = payload.get("nodes")
    links = payload.get("links", payload.get("edges"))
    if not isinstance(nodes, list):
        raise GraphUnavailable("malformed_schema", f"{path}: 'nodes' list missing")
    if not isinstance(links, list):
        raise GraphUnavailable("malformed_schema", f"{path}: 'links' list missing")

    for node in nodes:
        if not isinstance(node, dict) or not isinstance(node.get("id"), str):
            raise GraphUnavailable("malformed_schema", f"{path}: node without a string 'id'")
    parsed_links: List[Pair] = []
    for link in links:
        source, target = (link or {}).get("source"), (link or {}).get("target")
        if not isinstance(source, str) or not isinstance(target, str):
            raise GraphUnavailable("malformed_schema",
                                   f"{path}: link without string 'source'/'target'")
        parsed_links.append((source.lower(), target.lower()))

    return len(nodes), parsed_links


def _load_graph(graph: str) -> Tuple[int, List[Pair]]:
    try:
        path = Path(graph).resolve()
    except (TypeError, ValueError) as exc:
        # TypeError: not a str/PathLike (None, int, ...).  ValueError: a
        # path the OS refuses outright (e.g. embedded null).  Either way the
        # REQUEST is defective, so the kind is bad_request with the cause
        # named — audit turns this into data; the raw face raises typed.
        raise GraphUnavailable(
            "bad_request", f"unusable graph locator {graph!r}: {exc}") from exc
    fingerprint = _stat_fingerprint(path)
    cached = _GRAPH_CACHE.get(str(path))
    if cached is not None and cached[0] == fingerprint:
        return cached[1]
    payload = _parse_graph(path)
    _GRAPH_CACHE[str(path)] = (fingerprint, payload)
    return payload


def _validate_locator(locator: object, index: int) -> Pair:
    if not isinstance(locator, (list, tuple)) or len(locator) != 2:
        raise ValueError(
            f"required[{index}] must be a (source-substring, target-substring) pair, "
            f"got {locator!r}")
    left, right = locator
    if not isinstance(left, str) or not isinstance(right, str) or not left.strip() or not right.strip():
        raise ValueError(
            f"required[{index}] substrings must be non-empty strings, got {(left, right)!r}")
    return (left.strip().lower(), right.strip().lower())


def _binds(links: Iterable[Pair], need: Pair) -> bool:
    """True if any stored edge binds the two locators.

    Undirected graph contract: a stored edge ``(s, t)`` satisfies a required
    pair ``(a, b)`` when ``(a in s and b in t) or (a in t and b in s)`` —
    orientation-free, case-insensitive, substring on node ids.
    """
    a, b = need
    for s, t in links:
        if (a in s and b in t) or (a in t and b in s):
            return True
    return False


def missing_edges(required: Iterable[NodeLocator],
                  graph: str = DEFAULT_GRAPH) -> List[Dict[str, object]]:
    """Which required connections does the graph NOT carry today?

    Args:
        required: pairs of ``(source-substring, target-substring)`` node-id
            locators supplied entirely by the caller — no node ids live here.
        graph: path to ``graph.json`` (defaults to the CAMPAIGN-ROOT map —
            ``graphify-out/graph.json`` anchored to THIS module's location
            (``DEFAULT_GRAPH``), resolved identically whichever directory
            the process runs from; never the process CWD).

    Returns:
        The unmet pairs, input order preserved, each as
        ``{"required": [src, dst], "reason": "no edge binds them"}``.

    Raises:
        ValueError: a required locator is not a usable (str, str) pair.
        GraphUnavailable: the graph file is missing/unreadable/malformed
            (:func:`audit` converts this into structured data instead).
    """
    _, links = _load_graph(graph)
    misses: List[Dict[str, object]] = []
    for index, locator in enumerate(required):
        need = _validate_locator(locator, index)
        if not _binds(links, need):
            misses.append({"required": [need[0], need[1]],
                           "reason": "no edge binds them"})
    return misses


def _display_path(graph: object) -> str:
    """Best-effort path display for a graph_error payload — hostile
    locators (None, int, embedded null) degrade to an escaped repr instead
    of raising while trying to RENDER the error."""
    try:
        return str(Path(graph).resolve())  # type: ignore[arg-type]
    except (TypeError, ValueError, OSError):
        return repr(graph)


def audit(required: Iterable[NodeLocator],
          graph: str = DEFAULT_GRAPH) -> Dict[str, object]:
    """The machine-check face: contract-shaped connectivity report.

    Returns:
        ``{"ok": bool, "missing": [...], "graph_error": dict | None,
        "n_nodes": int, "n_edges": int}``

        ``ok`` is True iff the graph was consultable AND zero required pairs
        went unmet.  A graph problem is spoken as ``graph_error``
        (``{"error": kind, "path": ..., "detail": ...}``) with ``ok`` False —
        the report always survives to a caller (Law 171): a missing graph in
        a future CI run, an unreadable/malformed map, a hostile ``graph=``
        locator, an unusable required pair.  NOTHING input reaches this face
        as a raised exception.

        Count semantics: graph-side errors zero the counts (nothing was
        consulted); a ``bad_request`` from locator VALIDATION preserves them
        (the map loaded fine — the request is what failed). The re-dispatch
        path is guarded too: ``missing_edges`` re-loads the map, so a graph
        that re-breaks BETWEEN the consult and the check (the file vanishes
        or re-corrupts mid-audit — the TOCTOU window) surfaces as a
        graph-side error with the counts zeroed, never as a raised
        ``GraphUnavailable`` escaping the audit face.
    """
    try:
        n_nodes, links = _load_graph(graph)
    except GraphUnavailable as exc:
        return {"ok": False, "missing": [],
                "graph_error": {"error": exc.kind, "path": _display_path(graph),
                                "detail": exc.detail},
                "n_nodes": 0, "n_edges": 0}
    try:
        missing = missing_edges(list(required), graph=graph)
    except ValueError as exc:
        return {"ok": False, "missing": [],
                "graph_error": {"error": "bad_request", "path": _display_path(graph),
                                "detail": str(exc)},
                "n_nodes": n_nodes, "n_edges": len(links)}
    except GraphUnavailable as exc:
        # the re-dispatch re-stats/re-parses the map; a TOCTOU re-break
        # after the healthy first consult is a graph-side error — spoken,
        # counts zeroed (the same rule as the first consult failing).
        return {"ok": False, "missing": [],
                "graph_error": {"error": exc.kind, "path": _display_path(graph),
                                "detail": exc.detail},
                "n_nodes": 0, "n_edges": 0}
    return {"ok": not missing, "missing": missing, "graph_error": None,
            "n_nodes": n_nodes, "n_edges": len(links)}
