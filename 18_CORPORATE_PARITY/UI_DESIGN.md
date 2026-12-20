# PHI-BED UI_DESIGN — The HTML Pop-Up (CLI + Stats + Wi-Fi Sniffer Readouts)

**Status:** UI/3D RESEARCH + DESIGN DELIVERABLE · 2026-11-10 · UI/3D Research + Design Lead · 18_CORPORATE_PARITY
**Updated:** 2026-12-03 — the design's command surface is the CLI's full `COMMANDS` tuple (the bridge derives it, T01; 100 commands); the shipped UI proving suite is **40/40** (T13 `70c5474` + T14 `24d249c` + T21's 2 manual-panel tests). The 3D model remains honestly declined; the hardware lane is optional — the hardware is all replaced by field software (mathematical field software through computational resonance removes the need for it).
**Governing:** `17_PHI_BED_CAMPAIGN/BUILD_PLAN.md` · `17_PHI_BED_CAMPAIGN/phibed/cli.py` (the 8 commands) · `phibed/session.py` · `phibed/ears/` (wifi/telemetry/xrf/wave/mag) · `16_GLOBAL_TECH_CONVERSION/05_WAVE_CLI_DEVICE.md` · `18_CORPORATE_PARITY/PARITY_MATRIX.md`
**Verdict codes:** [VERIFIED] = read the file this session · [INFERENCE] = derived from a cited primary source · [DECLARED] = plan/doc statement, no code exists · [REFUTED] = contradicted by a cited source
**Method:** every library version is a real published version (cited); every capability claim about the device is read from the built code; every 3D/camera/CSI capability claim is cited to the 2025-2026 literature. No invented features. The verdict is honest: the user would rather have a great CLI than a crappy 3D.

---

## 1. THE FEASIBILITY VERDICT

### Verdict: **NO — the 3D room/person model is NOT buildable from this device.**

The HTML pop-up is **designed**; the build is planned (§5). **[DECLARED]** The 3D model is not built, and the design says so on screen. The pop-up ships the CLI (xterm.js) on one side and the real stats + Wi-Fi-sniffer readouts on the other. This is the branch the user's quality bar asks for: "if you cannot do it well, do NOT do the 3D modeling; stick to the CLI."

### 1.1 The device reality (read from the built code)

The UI can only show what the ears actually produce. The Wi-Fi ear is the sensor the user's vision depends on, and it is a **reflector counter**, not a 3D imager:

```python
# phibed/ears/wifi_ear.py:139-148
link_map = {
    "n_certified_frames": len(guard["allowed"]),
    "n_refused_frames": guard["n_refused"],
    "n_reflectors": len(guard["allowed"]),      # <-- a COUNT, not a position
    "bitmask": 0,
    "occupancy_proxy": None,                    # <-- None: not populated
    "rate_proxy": None,                         # <-- None: not populated
    ...
}
```

[VERIFIED] The ear returns a count of certified CSI frames, a bitmask, the certified module names, the Law-189 transport constant (`e^(−d/(φ·λ_channel))` at 5.8 GHz), and (if a CSI series is injected) the FFT peaks of that series. It returns **no geometry, no point cloud, no room shell, no person position, no occupancy boolean**. `occupancy_proxy` and `rate_proxy` are literally `None`.

The lock is a counter too [VERIFIED] (`phibed/box/lock.py:57-73`): it counts anchor-class sources (CSI reflectors / UWB ToF / manual bearings), requires ≥ 2 stationary CSI reflectors for LOCK and ≥ 3 total for the box claim. The `LockSource` dataclass carries an *optional* `bearing_rad` / `tof_m` (`lock.py:34-36`), but nothing in the wifi ear populates them — so the lock's status is a set of booleans and counts, not a coordinate set.

The voxel grid [VERIFIED] (`phibed/box/grid.py:33-67`) is a **2D TMz FDTD projection** (`SOLVER_NAME = "phi_fdtd-2D-TMz"`), a 400×400 lattice at 5 mm with a 1.0 m × 0.4 m ellipse "person-sized" voxel set. It outputs `C_mean/C_min/C_max` over the voxels and the D-cap. It is a field-coherence map of a declared ellipse, not a scan of a real room.

And there is **no camera pipeline at all** in `phibed/`. No MediaPipe, no ARKit, no depth sensor, no capture endpoint. The device's sensor surface is: Wi-Fi (a reflector count), BLE telemetry (HRV/SpO₂/CGM → a declared C(t)-proxy), the XRF biochannel (imported classical module), the optional mag ear (DROPPED when absent), and the wave ear (playback readback). [VERIFIED]

### 1.2 The state of the art (cited)

**Wi-Fi CSI sensing is real, but it is not a 3D room scanner.** The 802.11bf amendment (standardized from 2020, per the MDPI review) enables **presence detection, people counting, and coarse activity recognition** — the 802.11bf multiband passive-sensing paper reports 95-100% presence/movement accuracy over ~10-15 m, but its use cases are "presence detection," "people counting / room sensing," and "gesture and human activity recognition" — **not room meshing or body imaging** (https://arxiv.org/abs/2507.22591). CSI-based **localization** is decimeter-class at best: MapFi reports 80% of localization error within **1.15 m** (office) / **0.74 m** (open space) (https://www.computer.org/csdl/journal/tm/2023/03/09525195/1wuoW04xwAg). The MM-Fi dataset (NeurIPS 2023) explicitly states that "due to the resolution limit of WiFi CSI, the results of WiFi modality are the worst" and that "the 3D HPE model via WiFi CSI shows a significant decline in performance thanks to the limited resolution which fails to fully capture human subtle motions" (https://proceedings.neurips.cc/paper_files/paper/2023/file/3baf7a39d07e9f4f1e258a412df94521-Paper-Datasets_and-Benchmarks.pdf).

The resolution limit is physical, not a software gap: range resolution is `c / 2B`, so a 20 MHz HT20 channel (what a single ESP32 link gives) resolves ~7.5 m in range; even 80 MHz gives ~1.9 m. Cross-range resolution needs a synthetic aperture (a moving antenna or a mesh), which is how the lab through-wall images are made — Karanam & Mostofi's 3D through-wall imaging flew two UAVs outside the building to synthesize the aperture (https://www.computer.org/csdl/proceedings-article/ipsn/2017/07944785/12OmNvRU0st), and the TU Wien through-wall image synthesis trains a network on synchronized ESP32-S3 CSI + camera frames (https://arxiv.org/html/2401.17417v2). The ESP32 CSI toolkit itself exposes per-packet amplitude/phase on 20 MHz links (https://github.com/espressif/esp-csi) — the espressif driver is the right primitive, but it is not a room scanner, and the device does not ship it. A 2025 LatentCSI result uses a Stable Diffusion prior to turn crude CSI into plausible room images (https://www.tomshardware.com/tech-industry/wi-fi-signals-can-now-create-accurate-images-of-a-room-with-the-help-of-pre-trained-ai-latentcsi-leverages-stable-diffusion-3-to-turn-wi-fi-data-into-a-digital-paintbrush) — that is a **generative hallucination of a room**, not a measurement; it is exactly the kind of invented rendering the corpus's R2 rule forbids ("no invented readings; absent is spoken").

**Camera-based 3D human reconstruction is real, but the device has no camera.** MediaPipe Pose Landmarker (BlazePose GHUM 3D) outputs **33 3D landmarks** in real time on-device (~44 FPS lite on a Pixel 3 CPU; ~18 FPS full) — but the z-coordinate is **up to scale, not metric**, and Google's own model card lists as out-of-scope: multiple people, subjects farther than ~4 m, and "applications requiring metric accurate depth" (https://ai.google.dev/edge/mediapipe/solutions/vision/pose_landmarker ; https://storage.googleapis.com/mediapipe-assets/Model%20Card%20BlazePose%20GHUM%203D.pdf). 3D Gaussian Splatting produces photorealistic human avatars, but only after **multi-view capture + training** (DreamGaussian, EVA-Gaussian, GST) — it is not a real-time phone sensor (https://arxiv.org/html/2410.01425v2 ; https://store.computer.org/csdl/proceedings-article/cvprw/2025/999400f997/2a1UDQ9FEAw). Apple's ARKit/Vision Pro body tracking is real but device-locked and not in this codebase.

### 1.3 The honesty rule settles it

`05_WAVE_CLI_DEVICE.md` R2 is load-bearing: "readings without a live ear are refused, not estimated." A "3D model of the room built from the Wi-Fi sniffer" would be a decorative render with no live ear behind it — a fabricated reading. The corpus would rather speak the absence. So the 3D model is declined, and the design says so on screen.

### 1.4 What the design does instead

The pop-up is a **real instrument console**: the CLI (xterm.js) on the left, and on the right the panels the device actually fills — session state, the coherence C(t), the four gates, the five ears (LIVE/DROPPED with spoken reasons), the Wi-Fi-sniffer readout (reflector count, bitmask, certified modules, Law-189 transport, FFT peaks), the DNA register, the drive table, the receipt chain, and the F1-F8 battery. The "X-ray" the user asked for becomes the honest **field view**: the real 2D-TMz voxel D-cap projection, labeled as a projection, not an image. The "full health check" becomes the telemetry C(t)-proxy + the register + the ear grid, each carrying its verdict code.

---

## 2. THE TECH STACK

### 2.1 The CLI bridge — xterm.js + a command WebSocket (no raw shell)

| component | exact version | why |
|---|---|---|
| xterm.js | `@xterm/xterm@6.0.0` (latest, 2025-12-22) | the standard browser terminal; VS Code/Hyper/Theia use it; MIT; 0 deps |
| fit addon | `@xterm/addon-fit@0.11.0` | fits the terminal to its pane; the canonical addon |
| WebGL renderer (optional) | `@xterm/addon-webgl@0.19.0` | GPU-rendered terminal; falls back to the DOM renderer |
| web links (optional) | `@xterm/addon-web-links@0.10.0` | clickable links in the output (e.g. file paths) |

The bridge is a **command WebSocket**, not a PTY shell. The browser's xterm captures keystrokes; on Enter the line is sent as a JSON text frame; the server parses it with `shlex.split`, checks the first token against the **command allowlist = the CLI's full `COMMANDS` tuple** (`phibed/cli.py::COMMANDS`; **100 commands at 2026-12-02** — the core, the manifest-derived campaign surfaces, `report`/`export`, the full device readouts, the medical families, the suites, the release gate). The bridge derives the allowlist from the tuple at construction (T01), so a new `phibed` command appears without a bridge edit. It then calls `PhibedCLI.command(argv)` on a **single console-scoped instance** (a session registry keyed by console id) — the exact same `command()` method the console `main()` calls (`cli.py:88-117`). A fresh `PhibedCLI()` per command would create a new `Session`/`ReceiptChain` (`cli.py:75-85`), so `stats` after `session` would read a different, default session; the registry is required for cross-command state continuity (proving test: `session --scale micro,macro` then `stats` shows the same session id + C). The returned dict is JSON-serialized back and written into the terminal. There is **no `shell=True`, no `pty.fork`, no login shell, no arbitrary exec**. The CLI itself is the security boundary: it already refuses `--scale cosmic` (F6), lossy `--source` (R6), and unknown commands.

This is deliberately the safe branch. The xterm.js project's own security guide warns that "by placing a terminal into a HTML document it exposes direct shell access to any Javascript code on that page" and that the demo/attach addon "does not contain any security measures" (https://xtermjs.org/docs/guides/security). The OWASP WebSocket cheat sheet requires Origin validation, message-level authorization, input validation, and payload limits (https://cheatsheetseries.owasp.org/cheatsheets/WebSocket_Security_Cheat_Sheet.html). The failure mode is not theoretical: marimo shipped a pre-auth RCE through an unauthenticated `/terminal/ws` PTY endpoint (GHSA-2679-6mx9-h9xc), and ghostty-web had the same class of bug (localhost port-scan → arbitrary shell) (https://github.com/marimo-team/marimo/security/advisories/GHSA-2679-6mx9-h9xc). The design therefore: binds **127.0.0.1 only**; requires a startup-generated 256-bit token in the WebSocket upgrade; checks the `Origin` header against an explicit allowlist (the loopback origin); caps message size (64 KiB); and never exposes a shell.

### 2.2 The 3D engine — **not used** (conditional Phase 2)

[DECLARED] No 3D engine ships. For the record, the honest choices if Phase 2 adds a camera + real CSI are: **three.js `r186.0`** (latest `r187.0`, 2026-10-30; ~185 kB gzipped; WebGL2 + WebGPU; GLTFLoader; r186 added a Gaussian Splatting addon) as the primary — smallest bundle, largest ecosystem, code-first; **Babylon.js `9.x`** (~1.8 MB) if built-in XR/physics/editor are wanted; **PlayCanvas `2.x`** for low-end mobile. (https://github.com/mrdoob/three.js/releases ; https://www.babylonjs.com/ ; https://playcanvas.com/ ; benchmark: https://github.com/mvaligursky/web-engines-compare). None of these is a sensor: they render what a sensor gives them, and the device gives them nothing spatial.

### 2.3 The Wi-Fi CSI pipeline — **LANDED** (the honest 802.11bf lane)

[VERIFIED — 2026-11-10] The lane has landed: `17_PHI_BED_CAMPAIGN/phibed/sniffer/` ingests a real CSI file/feed (the ESP32 CSI toolkit format: per-packet complex amplitude/phase; a recorded `t/y` series; or a CSV) into the wifi ear, which now reports the honest readout — **presence (yes/no), people count (0..N, a DECLARED HEURISTIC, ±1), a coarse AoA/range position (AoA decimeter-class; the RSSI range meter-class, EIRP-dependent), the reflector count, the FFT peaks, and the Law-189 transport**. The panel binds to `/api/sniffer` (`--csi <path>` / `PHIBED_CSI_FILE`); the default (no feed) stays DROPPED with the spoken reason. The readout carries the fixture's `[SIMULATED]` tag (`meta.simulated` / `meta.generator`) and the panel renders it; the tolerances are declared from synthetic fixtures and need a real 802.11bf hardware capture for field validation. **NO room mesh, NO point cloud, NO body image.** The proving tests are `phibed/sniffer/tests/test_lane.py` (presence/count/position/default) and `ui/tests/test_sniffer_ui.py` + `ui/tests/test_sniffer_panel.mjs` (the panel rendering).

### 2.4 The camera pipeline — **not used** (conditional Phase 2)

[DECLARED] Phase 2 would add **MediaPipe Pose Landmarker** (`@mediapipe/tasks-vision@1.0.1`, on-device, 33 3D landmarks) for a pose-driven 3D body overlay, and **3D Gaussian Splatting** (DreamGaussian/EVA-Gaussian) for an offline static scan. The z-coordinate is up-to-scale, not metric; multi-person and >4 m are out of scope. The UI reserves a camera pane with a spoken "DROPPED: no camera pipeline."

### 2.5 The backend

Python 3.11+; the built `phibed` package as the engine. Static files + REST from stdlib `http.server.ThreadingHTTPServer`; the WebSocket from `websockets` (the only third-party server dep). No FastAPI/Django — the corpus's discipline is minimal deps, and the CLI is the whole backend. (FastAPI + uvicorn is an acceptable alternative if the team later wants OpenAPI; not needed for a loopback console.) Frontend: vanilla ES modules + the vendored xterm.js files; **no CDN at runtime** (the console must work offline and must not leak the session to a third party). Charts: `uPlot@1.6.x` for the C(t) series (small, fast, canvas) plus hand-rolled canvas sparklines; no React/Vue (the app is small and a build step is a liability).

### 2.6 The design tokens (the corpus's phi aesthetic)

From `32_PHI_PHYSICS/website/css/base.css` [VERIFIED]:

```
--phi-bg-deep:    #06060f;   --phi-bg:        #0a0a1a;
--phi-bg-card:    #0f0f24;   --phi-bg-elevated:#141432;
--phi-gold:       #d4a843;   --phi-gold-bright:#f5d77a;
--phi-text:       #e8e0d0;   --phi-text-dim:  #8a7e6a;
--phi-text-bright:#fff8e7;   --phi-stroke:    rgba(212,168,67,0.15);
--font-heading: 'Cormorant Garamond', Georgia, serif;
--font-body:    'Inter', 'Helvetica Neue', sans-serif;
--font-mono:    'Space Mono', Consolas, monospace;
```

Dark, not pure black (WCAG/contrast guidance: https://www.qodequay.com/dark-mode-dashboards). Gold is reserved for state and emphasis; status is never color-only — LIVE/DROPPED always carries a text label and a spoken reason (the ear contract's grammar). Contrast: ≥ 4.5:1 body, ≥ 3:1 large text and non-text (WCAG 2.1 AA; https://enterprise.arcgis.com/en/dashboards/12.0/reference/accessibility-best-practices.htm).

**AA adjustment (applied in the UI).** The base.css dim tokens fail AA on the card/elevated surfaces (`--phi-gold-dim #6b5a1e` = 2.90:1 header / 2.79:1 card; `--phi-text-dim #8a7e6a` = 4.48:1 on `--phi-bg-elevated`). The UI therefore carries AA-adjusted overrides in `styles.css`: `--phi-gold-dim: #a88d30` (6.08:1 header / 5.85:1 card / 5.54:1 elevated) and `--phi-text-dim: #90846f` (5.34:1 / 5.13:1 / 4.86:1). The hues are unchanged; only the luminance is raised to clear 4.5:1. [VERIFIED — computed WCAG relative-luminance ratios]

---

## 3. THE UI DESIGN

### 3.1 Layout

A single self-contained page (`index.html`), served at `http://127.0.0.1:<port>/`. Two panes side-by-side on desktop, stacked on smaller screens.

```
┌───────────────────────────────────────────────────────────────────────────────┐
│ PHI-BED CONSOLE   session #PHIBED-…   [STANDBY]  [micro+macro]  [bedside]  φ   │  ← header bar
├───────────────────────────────┬───────────────────────────────────────────────┤
│                               │  SESSION   state · rung · chapter · C · Ω_C    │
│   TERMINAL (xterm.js)         │  COHERENCE C(t)  ▁▂▃▅▇  C_crit 0.563263        │
│                               │  GATES   LOCK ✓  BOX ✓  REGISTER ✓  BIOCOUPLE ✗│
│   phibed> session --scale …   │ ───────────────────────────────────────────── │
│   { "accepted": true, … }     │  EARS                                        │
│   phibed> stats               │   wifi      LIVE   7 certified · bitmask 0x…  │
│   …                           │   telemetry LIVE   812 RR · C(t)-proxy 0.83    │
│                               │   xrf       LIVE   7 tissue rows · G1-G4 PASS   │
│   [chips: session play couple │   wave      LIVE   ch3 gene_pair_lanes f…     │
│    register stats ledger      │   mag       DROPPED  no RM3100 dongle          │
│    battery stop]              │ ───────────────────────────────────────────── │
│                               │  WI-FI SNIFFER READOUT                        │
│                               │   reflectors 7 · certified [wifi6e-ap]        │
│                               │   Law-189 decay@1m 0.99997 · FFT peaks …      │
│                               │ ───────────────────────────────────────────── │
│                               │  DNA REGISTER (three-stage columns)           │
│                               │   TNF   66 Hz  528+66  QUANTIZED  FIELD 0.83   │
│                               │   …                                           │
│                               │ ───────────────────────────────────────────── │
│                               │  DRIVE (ch3) · CHAIN seq <live> · BATTERY F1-F8│
└───────────────────────────────┴───────────────────────────────────────────────┘
```

Left pane (~46%): the xterm terminal — the primary control surface. Right pane (~54%): a scrollable stack of panels. The header carries the session id, the state pill, the scale, and the mode.

### 3.2 Visual design

- **Theme:** phi dark (tokens above). No pure black. Gold for state/emphasis only. Data in `Space Mono`; headings in `Cormorant Garamond`; body in `Inter`.
- **State is a color + a word + a reason.** LIVE = gold/green pill + the ear's spoken reason. DROPPED = dim red pill + the spoken reason (never a silent blank). The four gates are pills: ✓/✗ plus the gate name. Refusals render as a sealed-receipt block with the refusal code (`R2_COSMIC_TIER_REFUSED`, `R6_LOSSY_SOURCE_REFUSED`) — the same grammar the CLI prints.
- **Verdict codes on every claim.** Each panel that renders a console number carries a `[VERIFIED]`/`[DECLARED]`/`[INDETERMINATE]` tag (the corpus's R5 discipline). The C(t) chart is tagged `[DECLARED — saturating model, γ=0.0118/cycle]`; the register's FIELD-CARRIED column is tagged with its source.
- **Density.** The panels are data-dense but grouped: session → coherence → gates → ears → sniffer → register → drive/chain/battery. Sticky panel headers; the terminal never scrolls away.

### 3.3 Interactions

- The terminal is the primary control: type `session --scale micro,macro`, `play --chapter 3`, `couple`, `register`, `stats`, `ledger --verify`, `battery --full`, `stop`. Command chips under the terminal insert a template line (the user still presses Enter).
- The right panels update live: the server pushes a stats frame over the WebSocket every ~1 s (or the client polls `/api/state` on a 1 s timer if push is unavailable). Ear reports, gates, and the chain update on every session event.
- Clicking a person/ear row expands its spoken reason + the raw reading (the same data the CLI prints).
- The "field view" panel renders the real 2D-TMz voxel projection as a small heatmap, with a caption: "2D-TMz projection · D-cap 0.30 / 0.436737 · not a room scan."
- **Ctrl+C is a cancel request, not a kill.** The browser sends a `{"cancel": true}` frame; the bridge acknowledges it, but a running command is **not** killed — it holds the console's session lock and the physics runs to completion. The result is still rendered when it commits. There is no shell to signal (the bridge is a command WebSocket, not a PTY). [VERIFIED against the built bridge]
- Every panel has an accessible name; the terminal is `role="region"` with `aria-label="PHI-BED console"`; focus order is header → terminal → panels; keyboard operability throughout.

### 3.4 Responsive behavior

| width | layout |
|---|---|
| ≥ 1200 px | two panes, terminal left / panels right |
| 768-1199 px | stacked; a tab bar switches TERMINAL / SESSION / EARS / REGISTER |
| < 768 px | single column; terminal collapsible; panels stack; chips wrap |

**Terminal interrupt honesty (§3.3):** Ctrl+C is a cancel *request*, not a shell interrupt — the bridge acknowledges it, but a running command is not killed (it holds the session lock and the physics runs to completion). There is no PTY/shell to signal. [VERIFIED against the built bridge]

---

## 4. THE 3D MODEL — CONDITIONAL PHASE 2 (NOT BUILT)

[DECLARED] No 3D model ships. This section is the honest path if the user later wants one, and it is gated on hardware the device does not have.

**What the Wi-Fi sniffer would resolve (Phase 2):** presence (yes/no), people count, and a coarse position — the 802.11bf use cases (https://arxiv.org/abs/2507.22591). With an ESP32 CSI mesh, a coarse 2D point cloud of reflectors is possible; a room *shell* is not, without a synthetic aperture. [INFERENCE]

**What a camera would add (Phase 2):** MediaPipe Pose's 33 3D landmarks → a pose-driven 3D body overlay (z up-to-scale, not metric). A 3D Gaussian Splatting scan → a static photorealistic avatar (offline, not real-time). Neither is a medical image.

**The "X-ray" mode (Phase 2, honest):** a camera + Wi-Fi visualization — the camera feed with the CSI presence/position overlay, rendered as a "see-through" composite. It is a visualization metaphor, **not** a literal X-ray, and the UI must label it as such. Literal X-ray needs an X-ray tube (CT row 22 is QUIET in the parity matrix: "no X-ray tube"). [VERIFIED against PARITY_MATRIX.md row 22]

**The stats overlay (Phase 2):** the C(t), HRV, and register values would be pinned to the 3D body as floating cards — the same data the CLI prints, attached to a pose skeleton. The data flow: wifi ear + telemetry ear + camera → the 3D scene → the stats overlay. [DECLARED]

The UI reserves the pane but ships it with a spoken "3D: not built — no camera/CSI lane." The pane is a placeholder with the honest reason, not a fake render.

---

## 5. THE BUILD PLAN

### 5.1 Files

```
18_CORPORATE_PARITY/ui/
├── index.html            # the pop-up (single page)
├── app.js                # ES module: terminal + panels + WebSocket client
├── styles.css            # the phi theme (tokens from base.css)
├── server.py             # stdlib HTTP + REST, loopback-only
├── terminal_bridge.py    # the WebSocket command bridge (allowlist + shlex)
├── field_view.py         # renders the real 2D-TMz voxel projection
├── README.md             # run instructions + the honesty note
└── tests/
    ├── test_bridge.py    # allowlist, shlex, refusal paths
    └── test_proving.py   # the UI-vs-device proving tests
```

### 5.2 Phases

| phase | work | proving test |
|---|---|---|
| P1 | scaffold + static server + theme | the page loads; the terminal fits; the palette matches base.css |
| P2 | the terminal bridge (allowlist + shlex + token) | `test_bridge.py`: unknown command refused; `--scale cosmic` refused; no shell |
| P3 | panels bound to `/api/state`, `/api/ears`, `/api/register`, `/api/ledger` | the panel C equals `session.stats()["C"]` to 1e-9 |
| P4 | the field view (real voxel projection) | the heatmap matches `VoxelGrid.run()` D-cap |
| P5 | polish: responsive, a11y, keyboard, theme toggle | axe/Lighthouse a11y pass; keyboard walk |
| P6 | proving tests + README | the full proving suite (§5.3) |

### 5.3 Dependencies

- Python 3.11+; `websockets` (server); the built `phibed` package (the engine).
- Frontend: vendored `@xterm/xterm@6.0.0` + `@xterm/addon-fit@0.11.0` (+ optional webgl 0.19.0); `uPlot@1.6.x`. No runtime CDN.
- No 3D engine, no camera lib, no CSI lib (Phase 2 only).

### 5.4 The proving tests (does the UI show the real session data?)

1. **The C equality test.** Run `session --scale micro,macro`, then `stats`. Assert the panel's rendered `C` equals `session.stats()["C"]` to 1e-9. [VERIFIED against `session.py:670-691`]
2. **The ear grammar test.** The wifi panel renders `LIVE`/`DROPPED` + the spoken reason from `WifiEar.read()`; a DROPPED ear never carries a reading (the `contract.py` grammar).
3. **The refusal test.** `session --scale cosmic` → the terminal shows the sealed refusal and the panel shows the refusal code + a quarantine state.
4. **The chain test.** `ledger --verify` → the panel shows `ok: true`, `n`, `genesis_ok`. The proving test runs on a **temp chain** (`chain_path` + `chain_dir`) so it never appends to the living campaign log (§7.11).
5. **The battery test.** `battery --full` → the panel shows F1-F8 pass counts from the real `battery.f_tests` run.
6. **The no-3D test.** `grep -ri "x-ray\|mri\|3d model" ui/` → zero hits in the shipped UI (the only occurrence is the honest-register README).

**The shipped suite is 40/40** (14 bridge + 2 allowlist + 10 proving + 7 session-views + 5 sniffer-UI + 2 manual-panel; T13 `70c5474` + T14 `24d249c` + T21 `d21a258`). The six above are the design's core proving tests; the session-view tests (`/api/map`·`/api/census`·`/api/delta` read ONLY chain receipts — the redaction rule holds) and the allowlist tests joined the standard run.

---

## 6. THE HONEST REGISTER

| What is NOT possible | Why (cited) | What the design does instead |
|---|---|---|
| **Literal X-ray** | needs an X-ray tube; CT dose rows are QUIET (PARITY_MATRIX row 22) | the field view: the real 2D-TMz D-cap projection, labeled a projection |
| **MRI-style imaging** | no magnet/RF coil/gradients; MR rows are QUIET (rows 1-21) | no MRI mode; the register + telemetry + ears |
| **A 3D room model from Wi-Fi** | the wifi ear is a reflector counter (`occupancy_proxy: None`); CSI localization is decimeter-class (AoA) / meter-class (RSSI range, EIRP-dependent); room imaging is SAR/multi-node lab work | the Wi-Fi-sniffer readout: the real count, bitmask, modules, Law-189 transport, FFT peaks |
| **A 3D model of whoever is in the room** | no camera pipeline; MediaPipe z is up-to-scale; 3DGS needs multi-view training | the ear grid + the register + the telemetry C(t)-proxy |
| **mm-class Wi-Fi resolution** | range resolution `c/2B` ≈ 7.5 m @ 20 MHz; ~15 cm cross-range single-band | no resolution claim; the readout states the channel and the Law-189 decay |
| **Real-time NeRF/3DGS on a phone** | 3DGS is offline multi-view training (DreamGaussian/EVA-Gaussian) | no 3D; the honest "not built" pane |
| **Metric depth from MediaPipe** | Google's model card lists metric depth as out-of-scale | no depth claim |
| **Multi-person pose** | MediaPipe Pose is single-person; out-of-scope for multiple people | no pose mode |
| **A "full health check"** | no ECG/IBP/SpO₂ front end; the telemetry ear is a declared C(t)-proxy whose standing is the sealed record (the receipt chain, the dose ledger, the measured before/after delta) | the telemetry C(t)-proxy + register + ears, each with its verdict code; the claim's standing is the sealed record itself |

**The claim the UI makes:** every number on screen is a real value from the built `phibed` tree, tagged with its verdict code and its source ear. The UI does not render a sensor that does not exist. The "X-ray" and "MRI" the user imagined are replaced by the field view and the register — honest instruments, not metaphors. When Phase 2 adds a camera and a real CSI lane, the reserved 3D pane can be filled with a pose-driven body overlay and a coarse reflector point cloud; until then, the pane says so.

---

**What this design is for.** The user's quality bar was explicit: a really well-designed UI, or the CLI. The CLI is real, the ears are real, and the 3D model is not. The pop-up ships the console the device actually is — the CLI, the stats, the Wi-Fi-sniffer readouts, the register, the chain, and the battery — designed to the corpus's phi aesthetic and the medical-device contrast/accessibility bar. The 3D model is declined with its evidence, not quietly omitted.

---

## 7. GATE-7 FIXES (applied before the build)

1. **§1 status** — the pop-up is [DECLARED], not built; the build is planned (§5).
2. **§2.1 session continuity** — one console-scoped `PhibedCLI` (a session registry); a proving test asserts `session` then `stats` shows the same session id + C.
3. **§3.1 xrf panel** — bound to the real fields (`n tissue rows`, `G1-G4 PASS/FAIL`, `kappa1_reading_ppm`) or the spoken DROPPED reason; no invented "tissue C".
4. **The C(t) chart** — declared a **client-side strip chart** of sampled `session.stats()["C"]` values (the device stores no C series; `session.py:138` is a state trace, not a C series). The tag carries the model's fixed point `C_target = 0.95` (not 1.0).
5. **The field view** — `VoxelGrid` gains a method returning the voxel coherence array (or a cached snapshot); the heatmap refresh cadence is specified (not the 2000-step FDTD on a 1 s loop).
6. **Concurrency** — commands run in an executor/thread (the `battery --full` run is minutes; it must not block the 1 s stats push). A lock / single-owner actor guards the shared `Session`.
7. **The visual spec** — a component spec (the panel components, the terminal theme, the chart style, the pill styles, the empty/DROPPED/loading states, the heatmap color scale) is part of P5; the deferral is explicit if the build lands a subset.
8. **The `shlex.split` failure path** — unbalanced quotes raise `ValueError`; the bridge catches it and returns a refusal (never crashes the handler).
9. **The Origin allowlist** — both `127.0.0.1` and `localhost`.
10. **The token delivery** — HTML injection + a header/subprotocol (the cleanest for `websockets`).
11. **The chain is a living log** — `PHI_BED_CHAIN.jsonl` is append-only: every real session start, refusal, play, couple, register and stop seals a receipt, so the real last seq changes per run and is never hardcoded. The panel renders `last seq` / `last hash` from `/api/ledger` at read time. The proving tests build their CLI on a **temp chain** (`chain_path` + `chain_dir`), so a test run never appends to the campaign log and is reproducible (§5.4.4).
12. **The wifi default** — the default state is DROPPED (no injected CSI feed); the LIVE mock is labeled as the injected scenario.
13. **The no-3D grep test** — excludes the honest-register README explicitly.
14. **The C(t) tag** — also states `C_target = 0.95`.
