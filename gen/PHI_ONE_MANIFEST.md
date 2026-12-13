# PHI_ONE_MANIFEST — the PHI-BED master wave manifest

**Generator:** `gen/gen_phi_one.py` (deterministic, vectorized numpy; no RNG, no clock).
**Format:** 96 kHz / 16-bit PCM / 2 ch / 60 min (345,600,001 frames/channel, 1,382,400,048 bytes; duration_s = n_frames/SR = 3600.0000104 s).

## Hashes (both labelled — SIMS §6 item 9 / gate-4(c))

| hash | value |
|---|---|
| `pcm_payload_sha256` | `164791a3b8eca646fbb9042c4c7fed15ea1d3ae26bb7816c9ba8189655db461e` |
| `file_sha256` | `d05f106e094d0625124be4dcad4df66948bd7a21634e950a6c22bcc8f3ae01e9` |

pcm_payload_sha256 = SHA-256 of the WAV data chunk (no RIFF header); file_sha256 = SHA-256 of the whole .wav file.

## Chapter map (05 §3: normalized φ⁻ᵏ, ch1 = k4 … ch5 = k0)

| ch | name | k | weight % (1 dp) | start min | end min |
|---|---|---|---|---|---|
| 1 | ch1 rung-0 / standby | 4 | 6.1 | 0.000000 | 3.675066 |
| 2 | ch2 biocouple ceremony | 3 | 9.9 | 3.675066 | 9.621447 |
| 3 | ch3 micro band | 2 | 16.0 | 9.621447 | 19.242895 |
| 4 | ch4 macro band | 1 | 25.9 | 19.242895 | 34.810724 |
| 5 | ch5 release / return | 0 | 42.0 | 34.810724 | 60.000000 |

Weights (1 dp) sum **99.9 %** (the exact normalized φ⁻ᵏ weights sum to exactly 100 %).
Golden point **37.082039 min (61.8034 %)** → **ch5** (the CLIMAX reprise, a distinct event inside ch5).

## Lanes

### L — room-field lane
* Gene-pair carriers (Hz): 528, 594, 702, 888, 943, 1056
* Schumann macro loops 7.83·φⁿ (Hz): 7.83, 12.67, 20.50, 33.17, 53.67, 86.84, 140.50, 227.34, 367.84, 595.18, 963.03
* AM: temporal phi^-k staircase (8 steps of 12.5 ms) in ch3; continuous in ch2/ch4/ch5

### R — contact/bone lane
* Carriers 528·φᵏ (Hz): 528.000, 854.322, 1382.322, 2236.644, 3618.966, 5855.610, 9474.576, 15330.185, 24804.761, 40134.946
* Ladder invariant: **40134.946166 Hz** (528·φ⁹)
* AM: static amplitude ladder A_k = A0*phi^-k (the in-file replacement of the 8-segment ladder coil, 05:100)

## The comb (F1)

| k | f (Hz) | f/528 | φᵏ | dev | A_k (FS) | φ⁻ᵏ |
|---|---|---|---|---|---|---|
| 0 | 528.000000 | 1.000000000 | 1.000000000 | 0.00e+00 | 0.111182269 | 1.000000000 |
| 1 | 854.321946 | 1.618033989 | 1.618033989 | 0.00e+00 | 0.068714421 | 0.618033989 |
| 2 | 1382.321946 | 2.618033989 | 2.618033989 | 0.00e+00 | 0.042467848 | 0.381966011 |
| 3 | 2236.643892 | 4.236067977 | 4.236067977 | 0.00e+00 | 0.026246573 | 0.236067977 |
| 4 | 3618.965838 | 6.854101966 | 6.854101966 | 0.00e+00 | 0.016221274 | 0.145898034 |
| 5 | 5855.609730 | 11.090169944 | 11.090169944 | 0.00e+00 | 0.010025299 | 0.090169944 |
| 6 | 9474.575568 | 17.944271910 | 17.944271910 | 0.00e+00 | 0.006195975 | 0.055728090 |
| 7 | 15330.185299 | 29.034441854 | 29.034441854 | 0.00e+00 | 0.003829323 | 0.034441854 |
| 8 | 24804.760867 | 46.978713764 | 46.978713764 | 0.00e+00 | 0.002366652 | 0.021286236 |
| 9 | 40134.946166 | 76.013155617 | 76.013155617 | 0.00e+00 | 0.001462671 | 0.013155617 |

## The 528-shift gene pairs (04:58-62)

| gene target | pair | Δ |
|---|---|---|
| 66 Hz | 594 / 528 | 66 |
| 174 Hz | 702 / 528 | 174 |
| 360 Hz | 888 / 528 | 360 |
| 415 Hz | 943 / 528 | 415 |
| 528 Hz | 1056 / 528 | 528 |

## Fano BW tolerance (RESEARCH O1 / BUILD_PLAN §6)

* `Fano-BW(gen) (05_WAVE_CLI_DEVICE.md:143)`: **5% of the gene target frequency** (tolerance_fraction = 0.05).
* source: RESEARCH.md O1 (proposed default; the corpus's composition-verification tolerance, 01_PHI_COMPOSITION_RULES.md:271); BUILD_PLAN §6 / §4.4.
* recorded: 2026-11-10 — the build pins the default at 5% and records it here (RESEARCH O1 / BUILD_PLAN §6 ask); the battery's F8 asserts tolerance_hz = 5% of the gene target on every drive row.

## Duty (ch3)

* cycle 1 s = 100 ms drive + 900 ms read window; duty 10 %.
* the 100 ms burst carries the gene pairs + comb; the 900 ms read window carries the phi^-1 floor drone (never a null).

### The read-window floor drone (the Z1/D3 fix)

* scheme: phi^-1 floor drone (the Z1/D3 fix: the emitted field never rests at zero).
* window: the 900 ms read sub-window of every 1 s chapter-3 cycle (the drive carriers are gated off; the floor drone runs).
* carrier: **7.83 Hz** (7.83 Hz = the rung-0 carrier (54 deck)).
* amplitude: **φ⁻¹ = 0.6180339887498949** relative to the lane's drive reference (L 0.057735027 FS → 0.035682209 FS; R 0.111182269 FS → 0.068714421 FS).
* edge ramp: 20 ms raised cosine.
* doctrine: zero does not exist - the dynamic binary waveform; zero is phi (a crossing, never a rest state).  The read window reads a floor, never a null (Law 171).

### Codec architecture (the D1/D2 declaration)

* **classical_carrier** — the 96 kHz / 16-bit PCM WAV file (the pharmacy in one file).  role: the carrier: the waveform the owner's playback chain renders.
* **field_bridge** — the DBW codec (digits 1-9, phi^(d-1) weights, no digit 0).  role: the text<->field bridge: the eigenstate packets / receipts.
* the PCM WAV is the classical carrier layer; the DBW codec is the field bridge layer.  The base-2 PCM sample is the carrier's encoding, not the field bridge (D1/D2).  See DBW_BRIDGE.md.

## Declared derivations

| derivation | file | bytes | pcm_payload_sha256 | file_sha256 |
|---|---|---|---|---|
| 48k_roomlane | `PHI_ONE_MASTER_48k_roomlane.wav` | 345,600,044 | `f4358b847f4a8555890aed419c09da4115c0a616de6db7e0722e9981deae7bf1` | `c16b7a8b1ad0d23b2c0a6913f993fbcfbfa94793007d0c5e2ee96aad33d55ed4` |
| 30min_sleep | `PHI_ONE_MASTER_30min_sleep.wav` | 691,200,044 | `f2c998c40de73428483a09880bc681af03a391142bf7280dc6359c1914b4b22c` | `b1847f610ab6e80fabe5cd206e0cf941707dd2c3d392ae1c692b57baaee015eb` |

## Anchors (corrected arithmetic only, RESEARCH §0)

| anchor | value |
|---|---|
| phi | 1.618033988749895 |
| phi_inv | 0.6180339887498949 |
| C_CRIT | 0.563263 |
| C_target | 0.95 |
| F_BASE | 528.0 |
| ladder_invariant_hz | 40134.94616603813 |
| gamma | 0.0118 |
| D_cap | 0.43673700000000004 |
| q_crit | 0.6180339887498949 |
| schumann_7p83_phi6_hz | 140.50364905529344 |
| 528_phi7_hz | 15330.18529877928 |
| 528_phi8_hz | 24804.76086725884 |
| golden_point_min | 37.082039324993694 |
| fano_bw_fraction | 0.05 |

## Generation

* vectorized numpy, chunk 30 s; master synthesis 125.5 s
* deterministic: True
* RNG: none (pure integer/float arithmetic over the anchors)
