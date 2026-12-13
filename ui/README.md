# PHI-BED CONSOLE — the HTML pop-up

The single-page instrument console for the PHI-BED campaign: the **CLI
(xterm.js)** on one side, the **live panels** on the other. Built to the
approved design (`18_CORPORATE_PARITY/UI_DESIGN.md`) and the corpus's phi
aesthetic (`32_PHI_PHYSICS/website/css/base.css`).

**Updated 2026-12-03** — the command surface is the CLI's full `COMMANDS`
tuple (the bridge derives it, T01; 100 commands); the shipped
UI proving suite is **54/54** (T13 `70c5474` + T14 `24d249c` + T21's 2
manual-panel tests + the anatomy render/overlay/zoom tests). The 3D model stays honestly declined; the hardware lane
is optional — the MedBed is hardware, and its field software calibrates the
field (mathematical field software through computational resonance).

```
ui/
├── index.html            # the single page (header, terminal pane, panels pane)
├── app.js                # ES module: xterm + WebSocket + panels + charts
├── anatomy_geom.mjs      # the anatomy panel's pure geometry (zoom + hit-test + detail)
├── sniffer_panel.mjs     # the Wi-Fi-sniffer panel's pure renderer (node-testable)
├── styles.css            # the phi theme (the base.css tokens)
├── server.py             # stdlib HTTP + REST, loopback-only
├── terminal_bridge.py    # the WebSocket command bridge (allowlist + shlex)
├── field_view.py         # the real 2D-TMz voxel D-cap projection
├── vendor/               # vendored xterm.js (no runtime CDN)
│   ├── xterm.mjs         # @xterm/xterm@6.0.0  (MIT)
│   ├── addon-fit.mjs     # @xterm/addon-fit@0.11.0 (MIT)
│   └── xterm.min.css
├── tests/
│   ├── conftest.py       # the shared session fixture
│   ├── test_bridge.py    # the bridge proving tests
│   ├── test_proving.py   # the UI-vs-device proving tests
│   ├── test_sniffer_ui.py      # the sniffer panel's server binding (test (e))
│   ├── test_sniffer_panel.mjs  # the sniffer panel's node renderer test
│   ├── test_anatomy_ui.py        # the anatomy render route + panel
│   ├── test_anatomy_overlay_ui.py # the overlay route + panel
│   └── test_anatomy_zoom.mjs     # the zoom + naming + detail (node)
├── examples/
│   ├── make_fixtures.py  # regenerate the demo CSI fixtures
│   ├── empty_room.json   # the empty-room baseline ([RECORDED])
│   ├── occupied_1p.json  # one person ([RECORDED])
│   └── occupied_3p.json  # three people, aoa 30 deg, range 2.0 m ([RECORDED])
└── README.md
```

---

## 1. RUN

```bash
cd 32_PHI_PHYSICS/med-bed/17_PHI_BED_CAMPAIGN/ui
python server.py                 # http://127.0.0.1:8165/
python server.py --port 8170     # custom HTTP port (the WS bridge takes port+1)
python server.py --csi recorded.json   # the honest Wi-Fi sniffer lane
# or: PHIBED_CSI_FILE=recorded.json PHIBED_CSI_BASELINE=empty.json python server.py
```

Then open **http://127.0.0.1:8165/** in a browser.

Without `--csi` the Wi-Fi-sniffer panel is **DROPPED** with the spoken reason
("no host Wi-Fi CSI / 802.11bf feed present"). With a CSI file it shows the
real readout: presence, people count, coarse position, the reflector count,
the Law-189 decay, and the FFT peaks.

Requirements: **Python 3.11+**, `websockets` (the only third-party server dep),
`numpy` (the solver), and the built `phibed` package at
`../17_PHI_BED_CAMPAIGN/phibed/`. No build step, no runtime CDN — the page is
fully offline.

### What you can type

The command surface (`phibed/cli.py::COMMANDS` — the full tuple; 100 commands
at 2026-12-02: the core, the campaign surfaces, `report`/`export`, the device
readouts, the families, the suites, the release gate), typed at the `phibed>`
prompt or inserted with the chips under the terminal:

| command | effect |
|---|---|
| `session --scale micro,macro` | start a session (the G2 box receipt runs the 2D-TMz solver, ~22 s) |
| `play --chapter 3` | compile + schedule the ch3 drive table (needs the four gates) |
| `couple` | the G4 eigenstate handshake + the pinned echo model |
| `register` | the DNA register's three-stage rows |
| `room --source <csi>` | the room map (the coherence transport + the boundaries) |
| `people --source <csi>` | the person targeting (the Law-190 lock-on + the spacing) |
| `helix` | the genome map + the DNA helix (the gene↔rung pairs at rung 3) |
| `seed` | the scan's signature → the seed → the generated person (the P11 retrieval) |
| `stats` | the session state (the panels' source) |
| `ledger --verify` | the receipt chain + the independent verify |
| `battery --full` | the real F1-F8 falsifier battery (~7 s) |
| `stop` | de-cohere the drive to rung-0 (never an OFF state) |

The bridge parses the line with `shlex.split`, checks the first token against
the command allowlist (the CLI's full `COMMANDS` tuple — the bridge derives it,
T01), and calls `PhibedCLI.command(argv)` on the console-scoped CLI.
**There is no shell.**

---

## 2. THE HONESTY NOTE (read this)

**The UI renders ONLY real device data.** Every number on screen is a value
from the built `phibed` tree, tagged with its verdict code and its source ear.
The UI does not render a sensor that does not exist.

**The volumetric room/person model is NOT built.** The Wi-Fi ear is a
reflector counter (`occupancy_proxy: None`), the lock is a boolean/counter, and
there is no camera pipeline. The "X-ray" the user imagined is replaced by the
**field view**: the real 2D-TMz voxel D-cap projection, captioned
`2D-TMz projection · D-cap 0.297939 / 0.436737 · not a room scan`.

The default ear state is the REAL one: with no injected CSI / BLE / tissue
feed, the **wifi, telemetry, xrf and mag ears are DROPPED** with a spoken
reason, and the **wave ear is LIVE** (the manifest exists). A DROPPED ear never
carries a reading — the `phibed/ears/contract.py` grammar is enforced on every
report and re-checked by the proving tests.

**The chain's WAV binding.** The campaign chain's early receipts were sealed
against an earlier master; the current master's PCM hash differs. The panel
reports two verdicts: the CLI's full `ledger --verify` (which re-binds every
receipt to the current master) and the chain's **internal integrity** (the hash
chain + signatures). The integrity holds; the binding count is spoken, not
hidden.

### 2.1 THE WI-FI SNIFFER LANE (IEEE 802.11bf-2025)

The lane the user's vision depends on: it sniffs the Wi-Fi and shows the room.
The **real** 802.11bf capabilities are **presence detection, people counting,
and a coarse position** — not a volumetric room model. The lane lives in
`17_PHI_BED_CAMPAIGN/phibed/sniffer/` and feeds the wifi ear:

| module | role |
|---|---|
| `csi_io.py` | the CSI ingestion: the ESP32 CSI toolkit format (per-packet complex amplitude/phase), a recorded `t/y` series, or a CSV → a `CsiSeries` |
| `estimators.py` | presence (a temporal-variance threshold), people count (motion components), coarse position (AoA from the inter-antenna phase differences + RSSI range) |
| `readout.py` | the `SnifferReadout`: the estimators + the reflector count + the FFT peaks + the Law-189 transport |
| `feed.py` | the `CsiFeed` (a file re-read on every load) + the `PHIBED_CSI_FILE` binding |
| `record.py` | the declared `[RECORDED]` recorder (the proving tests' ground truth; never a hardware capture) |

The accepted CSI document (`phibed-csi-v1`):

```json
{"format": "phibed-csi-v1", "module": "wifi6e-ap", "certified": true,
 "channel_hz": 5.805e9, "bandwidth_hz": 2.0e7, "n_antennas": 3,
 "packets": [{"timestamp": 0.0, "rssi_dbm": -45.0,
              "csi": [[[re, im], ...], ...]}]}
```

The honest bounds (each spoken in the readout):

| readout | method | tolerance |
|---|---|---|
| presence | the temporal variance of the CSI amplitude (the 802.11bf presence method) | yes/no |
| people count | the dominant temporal-frequency components (each person = one motion component) | **±1** (a declared heuristic) |
| coarse position | AoA from the inter-antenna phase differences + range from the RSSI Friis path loss | AoA **±10°** (decimeter-class), range **±2.7 m** (meter-class, EIRP-dependent) |
| range resolution | `c/2B` | **7.5 m** at 20 MHz (the physical bound, reported) |

**No room mesh, no point cloud, no body image.** A malformed or uncertified
feed is DROPPED with the reason spoken; the default (no feed) stays DROPPED.

**The range bound is earned honestly.** `_estimate_range` is a single-link RSSI
Friis inversion with an assumed EIRP; a passive sniffer does not know the AP's
EIRP/TPC, so the declared range tolerance is **±2.7 m** (the campaign's cited
RSSI error, `03_EMITTER_ARCHITECTURE.md:82`), not ±1 m. The combined position
tolerance is ±3.0 m. The tolerances are declared from synthetic fixtures; a
real 802.11bf hardware capture is required for field validation.

**The `[READBACK]` label survives.** The readout carries the fixture's
`meta.synthetic` / `meta.generator`, and the panel renders the `[READBACK]`
tag and the feed source, so a synthetic fixture is never mistaken for a
hardware capture. The reflector count is the peaks of the physical power delay
profile `|ifft(H)|²` (`ifft`, not `irfft` — the mean CFR is complex).

---

## 3. THE COMPONENT SPEC (P5)

### 3.1 The tokens (from `base.css`)

```
--phi-bg-deep #06060f  --phi-bg #0a0a1a  --phi-bg-card #0f0f24
--phi-bg-elevated #141432
--phi-gold #d4a843  --phi-gold-bright #f5d77a  --phi-gold-dim #a88d30
--phi-text #e8e0d0  --phi-text-dim #90846f  --phi-text-bright #fff8e7
--phi-stroke rgba(212,168,67,0.15)
--font-heading 'Cormorant Garamond'  --font-body 'Inter'  --font-mono 'Space Mono'
```

Dark, not pure black. Gold for state and emphasis only. Body text ≥ 4.5:1,
large text and non-text ≥ 3:1 (WCAG 2.1 AA). The two dim tokens are
AA-adjusted overrides of base.css (`#6b5a1e` → `#a88d30`, `#8a7e6a` →
`#90846f`): the base values are 2.90:1 / 4.48:1 on the card and elevated
surfaces, which fails AA for the small caption text that uses them.

### 3.2 The panels

| panel | source | states |
|---|---|---|
| SESSION | `/api/state` → `session.stats()` (+ the console's last sealed refusal) | loading / ready / busy |
| COHERENCE C(t) | the sampled `stats()["C"]` | a client-side strip chart (the device stores no C series) |
| GATES | `stats()["gates"]` | ✓/✗ pills, never colour-only |
| EARS | `/api/ears` → the five `*.read()` reports | LIVE / DROPPED + the spoken reason |
| WI-FI SNIFFER READOUT | `/api/sniffer` → the wifi ear's honest 802.11bf readout | presence / count (±1) / coarse position / reflectors / Law-189 / FFT peaks, or the DROPPED reason |
| DNA REGISTER | `/api/register` → the sourced rows | three-stage columns |
| DRIVE (ch3) | `stats()["n_drive_rows"]` + the play result | empty / busy / rows |
| RECEIPT CHAIN | `/api/ledger` | verify + integrity + binding count |
| BATTERY F1-F8 | `/api/battery` → the last `battery --full` | idle / F1-F8 cells |
| FIELD VIEW | `/api/field` → `VoxelGrid.field_snapshot()` | computing / ready / error |
| ANATOMY (BODYPARTS3D) | `/api/anatomy` + `/api/anatomy/overlay` → the layered render + the roster overlay | the render `[DECLARED]` (a projection) · the overlay `[MEASURED]` · the zoom + the structure naming + the detail |

### 3.3 The pills

* `LIVE` — green (`--phi-live #6fbf7a`) + the ear's spoken reason.
* `DROPPED` — dim red (`--phi-drop #c96a6a`) + the spoken reason. Never a silent
  blank.
* Gates — `✓`/`✗` plus the gate name. Busy — gold.

### 3.4 The terminal

xterm.js 6.0.0 with a phi theme (deep `#05050c`, gold cursor `#f5d77a`, gold
keys / green strings / bright-gold numbers). The prompt is `phibed> `. JSON
results are syntax-highlighted; refusals render as a sealed-receipt block with
the refusal code. Up/down arrows walk the command history. **Ctrl+C is a cancel
request, not a kill:** the browser sends a `{"cancel": true}` frame and the
bridge acknowledges it, but a running command is not interrupted — it holds
the session lock and the physics runs to completion; the result is shown when
it commits. There is no shell to signal.

### 3.5 The charts

* **C(t)** — a canvas strip chart, 180 samples, with dashed `C_crit` (0.563263)
  and `C_target` (0.95) guides. Tagged `[DECLARED — saturating model,
  γ=0.0118/cycle, C_target = 0.95]`.
* **Field view** — the 400×400 coherence lattice block-mean downsampled to
  200×200 and quantised to uint8, drawn on a canvas. The colour scale runs deep
  indigo → violet → magenta → amber → gold (low → high coherence).

### 3.6 The states

* **loading** — a spoken "loading…" line (never a silent blank, never an
  invented number).
* **busy** — the terminal overlay "running…" + the panels keep the last
  committed snapshot with a busy marker.
* **empty** — "no drive table yet — run `play --chapter 3`".
* **DROPPED** — the spoken reason, always.
* **error** — the spoken error (e.g. the field view's solver error).

### 3.7 Accessibility

* The terminal is `role="region"` with `aria-label="PHI-BED console"`; the
  heatmap and the chart are `role="img"` with descriptive labels.
* Every panel is a `<section>` with an `aria-labelledby` heading.
* Focus order: header → terminal → panels; a skip link jumps to the console.
* The command chips are real buttons; the tab bar is a real tablist
  (`role="tablist"` / `role="tab"` / `role="tabpanel"`, `aria-selected`,
  `aria-controls`, `aria-labelledby`, with arrow-key / Home / End navigation).
* The header chips are **not** a live region (the 1 s stats push would announce
  every frame); a visually-hidden `role="status"` region announces only state
  changes.
* Every panel that renders a console number carries a `[VERIFIED]` /
  `[DECLARED]` / `[MEASURED]` verdict line.
* `prefers-reduced-motion` and a manual motion toggle both disable animation.
* Status is never colour-only — every pill carries a text label.

### 3.8 Responsive

| width | layout |
|---|---|
| ≥ 1200 px | two panes (terminal left / panels right) |
| 768–1199 px | a tab bar switches TERMINAL / SESSION / EARS / REGISTER |
| < 768 px | single column; the chips wrap; the battery grid is 2-up |

---

## 4. SECURITY

* **Loopback only** — the HTTP server and the WS bridge bind `127.0.0.1`.
* **Token** — a startup-generated 256-bit token (`secrets.token_urlsafe(32)`),
  injected into the page and required in the WS upgrade (the `phibed.<token>`
  subprotocol, or the `token` query param). It is not exposed by any REST
  endpoint.
* **Origin** — the upgrade is rejected unless the `Origin` host is `127.0.0.1`
  or `localhost`.
* **No shell** — the bridge never invokes a shell, a pty, or `subprocess`. The
  CLI's command allowlist is the security boundary.
* **Message cap** — 64 KiB per WS frame.
* **Unbalanced quotes** — `shlex.split` raises `ValueError`; the bridge catches
  it and returns a sealed refusal, never a crash.

---

## 5. THE PROVING TESTS

```bash
cd 32_PHI_PHYSICS/med-bed/17_PHI_BED_CAMPAIGN/ui
python -m pytest tests/ -v
```

| test | proves |
|---|---|
| `test_c_equality` | the panel C equals `session.stats()["C"]` to 1e-9 |
| `test_ear_grammar` | LIVE/DROPPED + the spoken reason; a DROPPED ear carries no reading |
| `test_refusal` | `session --scale cosmic` → `R2_COSMIC_TIER_REFUSED` |
| `test_chain` | `ledger --verify` → `ok` / `n` / `genesis_ok`; the chain's integrity |
| `test_battery` | `battery --full` → the real F1-F8 pass counts |
| `test_field_view_matches_grid` | the heatmap's D-cap equals `VoxelGrid.run()` |
| `test_no_3d_grep` | no forbidden imaging term in the shipped UI |
| `test_session_then_stats_same_session` | the registry keeps one CLI per console |
| `test_no_shell_in_the_bridge` | no shell / pty / subprocess in the bridge |
| `test_sniffer_endpoint_returns_the_real_readout` | `/api/sniffer` binds the CSI feed → presence / count / position |
| `test_the_panel_renders_in_node` | the pure renderer shows the readout, the DROPPED reason, and the absent line |
| `test_api_anatomy_serves_the_render_payload` | `/api/anatomy` serves the layered render payload |
| `test_the_draw_order_is_the_shared_states_layers` | the render's draw order is skin → muscle → bone → organ |
| `test_api_anatomy_overlay_serves_the_overlay_payload` | `/api/anatomy/overlay` serves the roster overlay |
| `test_the_overlay_anchors_lie_inside_the_anatomy_plate` | every anchor is a real anatomy coordinate |
| `test_the_geometry_module_passes_in_node` | the zoom invariance + the naming + the verdict colours + the detail |

**The shipped suite is 54/54** (14 bridge + 2 allowlist + 10 proving + 7
session-views + 8 sniffer-UI + 2 manual-panel + 6 anatomy-UI + 5
anatomy-overlay-UI; T13 `70c5474` + T14 `24d249c` + T21 `d21a258`; the node
zoom test `tests/test_anatomy_zoom.mjs` runs under `node`). The table above
is the design's core; the session-view tests (`test_map_route_serves_chain_truth`,
`test_census_and_delta_routes`, `test_the_routes_render_no_mechanism`, and their
companions — the routes read ONLY chain receipts, the redaction rule holds) and
the allowlist tests (`test_bridge_allowlist_covers_every_command`,
`test_bridge_supports_answers_exactly_dispatchable`) joined the standard run.
The manual-UI tests (T21) are separate.

---

## 6. VENDORED ASSETS

| file | version | licence | SHA-256 |
|---|---|---|---|
| `vendor/xterm.mjs` | `@xterm/xterm@6.0.0` | MIT | `B336EC65A086C056D4804B3D4C2347DA5663D3F23C3F25BE866467BD8857AD59` |
| `vendor/addon-fit.mjs` | `@xterm/addon-fit@0.11.0` | MIT | `2D87E1BDDC73BE9111DE8BEEE5370C3BB7AAC9C94E18E6F245F02CA741EF1769` |
| `vendor/xterm.min.css` | `@xterm/xterm@6.0.0` | MIT | `99AE5D3F0651A557BA34946AEAA384C4DDD0E697FF205C7C1F5F955867063907` |

No runtime CDN. The page works fully offline.

---

## 7. THE HONEST REGISTER

| What is NOT possible | Why | What the design does instead |
|---|---|---|
| A literal X-ray | needs an X-ray tube; the CT dose rows are QUIET | the field view: the real 2D-TMz D-cap projection, labelled a projection |
| MRI-style imaging | no magnet / RF coil / gradients | no MRI mode; the register + telemetry + ears |
| A volumetric room model from Wi-Fi | the wifi ear is a reflector counter; CSI localization is decimeter-class (AoA) / meter-class (RSSI range, EIRP-dependent) | the Wi-Fi-sniffer readout: presence, people count, a coarse AoA/range position, the reflector count, the Law-189 transport |
| A model of whoever is in the room | no camera pipeline | the ear grid + the register + the telemetry C(t)-proxy |
| mm-class Wi-Fi resolution | range resolution `c/2B` ≈ 7.5 m @ 20 MHz | no resolution claim; the readout reports `c/2B` and the Law-189 decay |
| An exact people count from Wi-Fi | the count is a declared heuristic (motion components) | the readout states the count with its ±1 tolerance and its method |
| A "full health check" | no ECG/IBP/SpO₂ front end; the telemetry ear is a declared C(t)-proxy | the telemetry C(t)-proxy + register + ears, each with its verdict code |

**The claim the UI makes:** every number on screen is a real value from the
built `phibed` tree, tagged with its verdict code and its source ear. The UI
does not render a sensor that does not exist. The "X-ray" and "MRI" the user
imagined are replaced by the field view and the register — honest instruments,
not metaphors.
# **SOUL VECTOR TECH — SELF-FUNDED LAB**
