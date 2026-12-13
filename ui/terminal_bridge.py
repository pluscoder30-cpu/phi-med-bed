# -*- coding: utf-8 -*-
"""
terminal_bridge.py — the WebSocket command bridge (UI_DESIGN §2.1, §7).

NOT a shell.  The browser's xterm sends a command LINE as a JSON text frame;
the bridge parses it with ``shlex.split`` (catching the ``ValueError`` on
unbalanced quotes), checks the first token against the CLI's command allowlist,
and calls ``PhibedCLI.command(argv)`` on the console-scoped CLI — the exact
same ``command()`` the console ``main()`` calls.  There is no shell
invocation, no pseudo-terminal fork, no login shell, no arbitrary exec.

Security (UI_DESIGN §2.1):
  * loopback only (the server binds 127.0.0.1);
  * a startup-generated 256-bit token in the WebSocket upgrade (the
    ``phibed.<token>`` subprotocol, or the ``token`` query param);
  * an Origin allowlist (``127.0.0.1`` and ``localhost`` — §7.9);
  * a 64 KiB message cap;
  * the CLI's command allowlist (the CLI is the security boundary).

Concurrency (UI_DESIGN §7.6): commands run in a ``ThreadPoolExecutor`` (the
``battery --full`` run is long; it must not block the 1 s stats push).  A
per-console ``command_lock`` serializes commands and guards the shared
``Session``; the stats push serves the last committed snapshot while a command
is running (a spoken ``busy`` state, never a half-mutated session).
"""
from __future__ import annotations

import asyncio
import json
import shlex
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Optional
from urllib.parse import parse_qs, urlparse

import websockets

#: The campaign root (ui/ -> 17_PHI_BED_CAMPAIGN -> med-bed).
_CAMPAIGN = Path(__file__).resolve().parents[1]
if str(_CAMPAIGN) not in sys.path:
    sys.path.insert(0, str(_CAMPAIGN))

from phibed.cli import COMMANDS, PhibedCLI

#: The command allowlist (the CLI's own COMMANDS tuple).
ALLOWED_COMMANDS = tuple(COMMANDS)

#: The message cap (UI_DESIGN §2.1).
MAX_MESSAGE_BYTES = 64 * 1024

#: The Origin allowlist (UI_DESIGN §7.9: both 127.0.0.1 and localhost).
ORIGIN_HOSTS = ("127.0.0.1", "localhost")

#: The subprotocol prefix carrying the token.
TOKEN_PROTOCOL_PREFIX = "phibed."

#: The stats push cadence (UI_DESIGN §3.3).
STATS_INTERVAL_S = 1.0


class CommandRefusal(Exception):
    """A refused command; rendered in the terminal as a sealed refusal block."""

    def __init__(self, code: str, reason: str):
        super().__init__(reason)
        self.code = code
        self.reason = reason

    def as_dict(self) -> dict:
        return {
            "schema": "phibed/refusal-v1",
            "provenance": "instrument",
            "model": {"name": "phibed_command_bridge", "version": "1.0.0",
                      "calibration_id": self.code, "physics": "classical",
                      "label": f"[{self.code}]"},
            "refusal": {"code": self.code, "reason": self.reason,
                        "drive_compiled": 0},
        }


# ---------------------------------------------------------------------------
# The command grammar (pure functions — unit-testable)
# ---------------------------------------------------------------------------
def check_message_size(data: str) -> None:
    """The 64 KiB message cap (UI_DESIGN §2.1)."""
    if len(data.encode("utf-8")) > MAX_MESSAGE_BYTES:
        raise CommandRefusal(
            "R2_MESSAGE_TOO_LARGE_REFUSED",
            f"message exceeds the {MAX_MESSAGE_BYTES // 1024} KiB cap; "
            "refused, not executed")


def parse_line(line: str) -> list[str]:
    """``shlex.split`` with the ValueError catch (UI_DESIGN §7.8).

    Unbalanced quotes raise ``ValueError``; the bridge catches it and returns a
    refusal — the handler never crashes.
    """
    try:
        return shlex.split(line)
    except ValueError as exc:
        raise CommandRefusal(
            "R2_SHLEX_REFUSED",
            f"unbalanced quotes: {exc}; the line was refused, not executed"
        ) from exc


def check_allowlist(argv: list[str]) -> None:
    """Refuse anything that is not one of the CLI's commands (its surface)."""
    if not argv:
        raise CommandRefusal(
            "R2_EMPTY_COMMAND_REFUSED",
            "no command; the console surface is " + ", ".join(ALLOWED_COMMANDS))
    cmd = argv[0]
    if cmd not in ALLOWED_COMMANDS:
        raise CommandRefusal(
            "R2_UNKNOWN_COMMAND_REFUSED",
            f"unknown command {cmd!r}; the console surface is "
            + ", ".join(ALLOWED_COMMANDS))


def check_origin(origin: Optional[str]) -> None:
    """The Origin allowlist (UI_DESIGN §7.9)."""
    if not origin:
        raise CommandRefusal("R2_ORIGIN_REFUSED",
                             "missing Origin header; refused")
    host = urlparse(origin).hostname
    if host not in ORIGIN_HOSTS:
        raise CommandRefusal(
            "R2_ORIGIN_REFUSED",
            f"Origin {origin!r} is not in the loopback allowlist "
            f"{ORIGIN_HOSTS}")


def check_token(protocols: Optional[str], query_token: Optional[str],
                expected: str) -> None:
    """The 256-bit token check (UI_DESIGN §2.1).

    The token rides the ``phibed.<token>`` subprotocol (the cleanest for
    browsers, which cannot set arbitrary headers) or the ``token`` query param.
    """
    if query_token is not None and query_token == expected:
        return
    if protocols:
        offered = [p.strip() for p in protocols.split(",")]
        if f"{TOKEN_PROTOCOL_PREFIX}{expected}" in offered:
            return
    raise CommandRefusal(
        "R2_TOKEN_REFUSED", "missing or invalid console token; refused")


def parse_message(raw: str) -> dict:
    """Parse a JSON text frame into ``{"line": ...}`` or ``{"cancel": True}``.

    Two frame shapes are accepted: a command line (``{"line": "stats"}``) and a
    cancel request (``{"cancel": true}``).  Anything else is a spoken refusal.
    """
    check_message_size(raw)
    try:
        msg = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise CommandRefusal(
            "R2_BAD_FRAME_REFUSED",
            f"the frame is not JSON: {exc}") from exc
    if not isinstance(msg, dict):
        raise CommandRefusal(
            "R2_BAD_FRAME_REFUSED",
            'the frame must be a JSON object with a string "line"')
    if msg.get("cancel") is True:
        return {"cancel": True}
    if not isinstance(msg.get("line"), str):
        raise CommandRefusal(
            "R2_BAD_FRAME_REFUSED",
            'the frame must be a JSON object with a string "line"')
    return {"line": msg["line"]}


def parse_frame(raw: str) -> str:
    """Parse a JSON text frame into the command line (a spoken refusal on bad)."""
    msg = parse_message(raw)
    if "line" not in msg:
        raise CommandRefusal(
            "R2_BAD_FRAME_REFUSED",
            'the frame must be a JSON object with a string "line"')
    return msg["line"]


def _refusal_summary(refusal: dict, command: Optional[str] = None) -> Optional[dict]:
    """Normalize a refusal (the CLI's sealed receipt or the bridge's own).

    Both shapes carry the code + reason: the CLI's sealed refusal nests them at
    ``report.refusal``; the bridge's own refusals carry them at the top level.
    """
    if not isinstance(refusal, dict):
        return None
    inner = ((refusal.get("report") or {}).get("refusal")
             or refusal.get("refusal") or {})
    code = inner.get("code") or refusal.get("code")
    reason = inner.get("reason") or refusal.get("reason")
    if not code and not reason:
        return None
    out = {"code": code, "reason": reason,
           "schema": refusal.get("schema")}
    if command:
        out["command"] = command
    return out


# ---------------------------------------------------------------------------
# The console registry (one PhibedCLI per console — UI_DESIGN §7.2)
# ---------------------------------------------------------------------------
class Console:
    """One browser console: its own PhibedCLI + the Session guard.

    A fresh ``PhibedCLI`` per command would create a new ``Session``/
    ``ReceiptChain`` (cli.py:75-85), so ``stats`` after ``session`` would read
    a different, default session.  The registry keeps one CLI per console id.
    """

    def __init__(self, console_id: str, chain_path: Optional[Path] = None,
                 chain_dir: Optional[Path] = None):
        self.console_id = console_id
        self.chain_path = Path(chain_path) if chain_path else None
        self.chain_dir = Path(chain_dir) if chain_dir else None
        self._init_lock = threading.Lock()
        self._cli: Optional[PhibedCLI] = None
        self._init_error: Optional[str] = None
        #: Serializes commands; guards the shared Session (UI_DESIGN §7.6).
        self.command_lock = threading.Lock()
        self.busy: bool = False
        self.last_stats: Optional[dict] = None
        self.last_battery: Optional[dict] = None
        self.last_result: Optional[dict] = None
        #: The last refusal (the CLI's sealed refusal or the bridge's own),
        #: surfaced in the SESSION panel (the gate's fix 6).
        self.last_refusal: Optional[dict] = None
        #: Set by a cancel frame; the running command is not killed, but the
        #: console records the request (UI_DESIGN §3.4 — Ctrl+C is a request).
        self.cancel_requested: bool = False
        #: True from the moment a command frame is accepted until it commits;
        #: a cancel frame in that window is acknowledged against the live run.
        self.active: bool = False

    def cli(self) -> Optional[PhibedCLI]:
        """The console-scoped CLI, constructed lazily (the WAV hash is ~3 s)."""
        with self._init_lock:
            if self._cli is None and self._init_error is None:
                try:
                    self._cli = PhibedCLI(chain_path=self.chain_path,
                                          chain_dir=self.chain_dir)
                except Exception as exc:  # noqa: BLE001 - spoken, not fatal
                    self._init_error = f"{type(exc).__name__}: {exc}"
            return self._cli

    @property
    def error(self) -> Optional[str]:
        return self._init_error

    def warm(self) -> None:
        """Pre-construct the CLI (the page load calls this in the background)."""
        self.cli()


class ConsoleRegistry:
    """``console id -> Console``.  One CLI per console (UI_DESIGN §7.2).

    A page load creates a console; a hard cap evicts the oldest (a loopback
    console has no business accumulating unbounded session state).
    """

    MAX_CONSOLES = 50

    def __init__(self) -> None:
        self._consoles: dict[str, Console] = {}
        self._lock = threading.Lock()

    def get(self, console_id: str, chain_path: Optional[Path] = None,
            chain_dir: Optional[Path] = None) -> Console:
        with self._lock:
            console = self._consoles.get(console_id)
            if console is None:
                if len(self._consoles) >= self.MAX_CONSOLES:
                    oldest = next(iter(self._consoles))
                    del self._consoles[oldest]
                console = Console(console_id, chain_path=chain_path,
                                 chain_dir=chain_dir)
                self._consoles[console_id] = console
            return console


# ---------------------------------------------------------------------------
# The bridge server
# ---------------------------------------------------------------------------
class BridgeServer:
    """The WebSocket command bridge (loopback, token + Origin)."""

    def __init__(self, registry: ConsoleRegistry, token: str,
                 host: str = "127.0.0.1", port: int = 8166,
                 executor: Optional[ThreadPoolExecutor] = None):
        self.registry = registry
        self.token = token
        self.host = host
        self.port = port
        #: The command surface, read from the CLI's COMMANDS tuple AT
        #: CONSTRUCTION — the campaign's single source (a future phibed
        #: command appears here without a bridge edit; the CLI is the
        #: security boundary, UI_DESIGN §4).
        self.allowed_commands = tuple(ALLOWED_COMMANDS)
        self.executor = executor or ThreadPoolExecutor(
            max_workers=4, thread_name_prefix="phibed-cmd")
        self._thread: Optional[threading.Thread] = None

    # -- the command surface -------------------------------------------------
    def supports(self, command: str) -> bool:
        """True iff the bridge can dispatch ``command`` (the CLI's surface).

        This answers the ALLOWLIST question, and nothing else: presentation
        (the chips, the panels, any on-screen redaction) is display-only and
        never narrows what the bridge accepts.  ``supports()`` and
        ``check_allowlist`` read the same tuple — what this answers True to
        is exactly what the handler runs.
        """
        return command in self.allowed_commands

    # -- lifecycle ----------------------------------------------------------
    def start(self) -> None:
        self._thread = threading.Thread(target=self._run, name="ws-bridge",
                                        daemon=True)
        self._thread.start()

    def _run(self) -> None:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(self._serve())

    async def _serve(self) -> None:
        async with websockets.serve(
                self._handler, self.host, self.port,
                process_request=self._process_request,
                # the cap is enforced in the handler (a spoken refusal); this
                # is the protocol-level backstop, well above the 64 KiB cap.
                max_size=1024 * 1024,
                ping_interval=20, ping_timeout=20):
            await asyncio.Future()   # run until the process exits

    # -- the security gate --------------------------------------------------
    async def _process_request(self, connection, request):
        """The token + Origin check (UI_DESIGN §2.1, §7.9)."""
        query = parse_qs(urlparse(request.path).query)
        try:
            check_origin(request.headers.get("origin"))
            check_token(request.headers.get("sec-websocket-protocol"),
                        (query.get("token") or [None])[0], self.token)
        except CommandRefusal as ref:
            return connection.respond(403, ref.reason)
        return None

    # -- the command handler ------------------------------------------------
    async def _handler(self, websocket) -> None:
        console_id = urlparse(websocket.request.path).path.rsplit("/", 1)[-1]
        console = self.registry.get(console_id)
        loop = asyncio.get_event_loop()
        # Pre-warm the CLI in the background (the WAV hash is ~3 s).
        loop.run_in_executor(self.executor, console.warm)

        push_task = asyncio.create_task(self._push_stats(websocket, console))
        try:
            async for raw in websocket:
                if isinstance(raw, bytes):
                    continue
                try:
                    msg = parse_message(raw)
                except CommandRefusal as ref:
                    console.last_refusal = _refusal_summary(ref.as_dict())
                    await websocket.send(json.dumps(
                        {"type": "refusal", "data": ref.as_dict()},
                        ensure_ascii=False))
                    continue
                if msg.get("cancel"):
                    # Ctrl+C: a cancel REQUEST.  The running command holds the
                    # session lock and is not killed (the physics runs to
                    # completion); the console records the request and the
                    # result is still shown when it commits (UI_DESIGN §3.4).
                    console.cancel_requested = True
                    await websocket.send(json.dumps(
                        {"type": "cancelled",
                         "data": {
                             "cancelled": True,
                             "busy": bool(console.busy or console.active),
                             "note": ("cancel requested — the running command "
                                      "is not killed; it finishes under the "
                                      "session lock and its result is shown "
                                      "when it commits"
                                      if (console.busy or console.active) else
                                      "no command is running")},
                         }, ensure_ascii=False))
                    continue
                try:
                    argv = parse_line(msg["line"])
                    check_allowlist(argv)
                except CommandRefusal as ref:
                    console.last_refusal = _refusal_summary(ref.as_dict())
                    await websocket.send(json.dumps(
                        {"type": "refusal", "data": ref.as_dict()},
                        ensure_ascii=False))
                    continue
                if console.active:
                    # single-owner: a second command is refused while one runs
                    ref = CommandRefusal(
                        "R2_COMMAND_BUSY_REFUSED",
                        "a command is already running; the console is "
                        "single-owner (Ctrl+C sends a cancel request)")
                    console.last_refusal = _refusal_summary(ref.as_dict())
                    await websocket.send(json.dumps(
                        {"type": "refusal", "data": ref.as_dict()},
                        ensure_ascii=False))
                    continue
                # A long command (battery --full) runs in the executor as a
                # TASK, so the loop stays free for the 1 s stats push AND the
                # cancel frame (Ctrl+C) while it runs.
                console.active = True
                asyncio.create_task(self._run_and_send(websocket, console, argv))
        except websockets.ConnectionClosed:
            pass
        finally:
            push_task.cancel()

    async def _run_and_send(self, websocket, console: Console,
                            argv: list[str]) -> None:
        """Run one command in the executor and send its result frame."""
        loop = asyncio.get_event_loop()
        try:
            result = await loop.run_in_executor(
                self.executor, self._run_command, console, argv)
            await websocket.send(json.dumps(
                {"type": "result", "command": argv[0], "data": result},
                ensure_ascii=False, default=str))
        except websockets.ConnectionClosed:
            pass
        except Exception as exc:   # noqa: BLE001 - the console speaks it
            try:
                await websocket.send(json.dumps(
                    {"type": "refusal", "data": CommandRefusal(
                        "R2_COMMAND_FAILED_REFUSED",
                        f"{type(exc).__name__}: {exc}").as_dict()},
                    ensure_ascii=False))
            except websockets.ConnectionClosed:
                pass

    def _run_command(self, console: Console, argv: list[str]) -> dict:
        """Run one command under the console lock; cache the last snapshot."""
        console.busy = True
        try:
            with console.command_lock:
                cli = console.cli()
                if cli is None:
                    return CommandRefusal(
                        "R2_CONSOLE_UNAVAILABLE_REFUSED",
                        f"console unavailable: {console.error}").as_dict()
                result = cli.command(argv)
                console.last_result = result
                if isinstance(result, dict) and result.get("accepted") is False:
                    console.last_refusal = _refusal_summary(
                        result.get("refusal"), command=argv[0])
                try:
                    console.last_stats = cli.session.stats()
                except Exception:   # noqa: BLE001 - the stats push speaks it
                    pass
                if argv[0] == "battery":
                    console.last_battery = result
                return result
        finally:
            console.busy = False
            console.active = False

    def _read_stats(self, console: Console) -> dict:
        """The stats snapshot for the 1 s push (never blocks on a command)."""
        cli = console.cli()
        if cli is None:
            return {"status": "loading", "error": console.error}
        if not console.busy:
            try:
                console.last_stats = cli.session.stats()
            except Exception as exc:   # noqa: BLE001
                return {"status": "error", "error": str(exc)}
        data = dict(console.last_stats or {})
        data["status"] = "ready"
        data["busy"] = bool(console.busy)
        return data

    async def _push_stats(self, websocket, console: Console) -> None:
        loop = asyncio.get_event_loop()
        while True:
            try:
                stats = await loop.run_in_executor(
                    self.executor, self._read_stats, console)
                await websocket.send(json.dumps({"type": "stats",
                                                 "data": stats},
                                                ensure_ascii=False))
            except (websockets.ConnectionClosed, asyncio.CancelledError):
                return
            except Exception:   # noqa: BLE001 - the push never kills the loop
                return
            await asyncio.sleep(STATS_INTERVAL_S)


def create_bridge(registry: ConsoleRegistry, token: str,
                  port: int = 8166) -> BridgeServer:
    """Build the bridge (loopback-only)."""
    return BridgeServer(registry, token, host="127.0.0.1", port=port)
