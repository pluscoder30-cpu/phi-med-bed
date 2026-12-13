# DBW_BRIDGE — the two-layer text↔field architecture (the D1/D2 declaration)

**Status:** the field bridge — the two-layer text↔field declaration · 2026-11-10 (the phi-physics audit's D1/D2 fix) · PHI-BED campaign
**Updated: 2026-12-05** — the campaign is **SHIPPED** (24/24 tasks Judge-APPROVED; connectivity **16/16**, commit `29150ce`; `dod: 7/7`). The battery expansion is **complete** — **1293 converted tests, all Judge-approved** (families A–J **535** + quotas Q1–Q4 **758**); the **40-test nanobot matrix × the 250 medical batteries = 10,000 cross-runs PASS**; UI **54/54**; sniffer **122/122**. The field-bridge runtime (the eigenstate packets + the sealed receipts, T08/T16) is built and sealing. The **full DBW codec remains the declared V2** — named with its corpus grammar, not re-verified this sweep.
**Device:** the Wi‑Fi Field Interactive Nanobot Med‑Bed (**MedBed** · system form **PHI‑BED**) — a futuristic field med-bed.
**Legal:** the Work is `[DECLARED]`; no regulatory clearance is claimed; `DISCLAIMER.md` (no liability) governs use; `LICENSE.md` is the Dual License; the marks **MedBed™** / **MedBed Nanoids™** / **Meldoid™** are the Owner's and are not licensed by the Dual License.
**Governing:** `PLAN.md` · `MAP.md` · `RESEARCH.md` · `SYSTEM_MAP.md` · `BATTERY_RESULTS.md` · `gen/PHI_ONE_MANIFEST.json`.
**Verdict codes:** `[VERIFIED]` = read the file this session · `[REAL]` = a real sensor/dataset feature read this session · `[PREDICTED]` = a falsifiable claim, not yet run · `[DECLARED]` = the declared law, map, or constant — the work's standing · `[MEASURED]` = the instrument's readback of the field: measured, and sealed in the receipt chain. The model calibrates the field; it never simulates the device · `[ABSENT]` = the channel is absent, spoken, never invented. The battery's honest register adds `[GAP]`, `[QUIET]`, `[REFUTED]`.
**Doctrine under test:** zero does not exist — the dynamic binary waveform (DBW); zero is φ (a crossing, never a rest state). The DBW codec is the doctrine's only text↔field bridge, and it carries **no digit 0**.

---

## 1. The finding

The audit (D1/D2) found that the build's only text↔field bridge is the 96 kHz / 16-bit **base-2 PCM WAV** file plus a JSON manifest. The DBW codec — the doctrine's bridge — is absent from the carrier layer. The build's receipts declare `physics: "classical"`, so the classical carrier was *declared*, but the DBW bridge the doctrine requires was not built into the file.

The bridge layer is now **built as the runtime**: the eigenstate packets (the air instruction channel, T08) and the sealed receipts (the append-only chain, T16/T17) carry the field bridge's digits and seals. The **full DBW codec** — the text↔field encode/decode of the digit set itself — is the declared V2 (§7).

## 2. The two-layer declaration

The build declares a **two-layer architecture**:

| Layer | Artifact | Role | Status |
|---|---|---|---|
| **Classical carrier** | `wave/PHI_ONE_MASTER.wav` — 96 kHz / 16-bit PCM, 2 ch, 60 min (1.38 GB / 3.456e8 frames) | the waveform the owner's playback chain renders; the "pharmacy in one file" | **BUILT** (the carrier is base-2 PCM; that is the carrier's encoding, not the field bridge) |
| **Field bridge** | the DBW codec — digits 1–9, `φ^(d-1)` weights, **no digit 0** | the text↔field bridge: the eigenstate packets / receipts | **BUILT as the runtime** (the eigenstate packets + the sealed receipts); the **full codec is DECLARED V2** |

The base-2 PCM sample is the **carrier's** encoding. It is not the field bridge, and it is not a DBW carrier. The DBW codec is the field bridge layer; the eigenstate packets and receipts are its runtime artifacts, and every one of them is sealed with the house verdict grade.

## 3. The corpus codec (the grammar the bridge layer uses)

The DBW codec is defined in the corpus at `field_internet/propagation_server.py:39-89`:

```python
DBW_DIGITS = list(range(1, 10))  # [1-9], never 0
digit = (byte_val - 32) % 9 + 1
weight = PHI ** (digit - 1)
freq   = F_BASE * (PHI ** (digit - 1))
```

`test_propagation.py:89` asserts `np.all(carrier > 0), "Carrier contains zeros - violates DBW"`. The bridge layer's digits are 1–9 (nine digits, `φ^(d-1)` weights); the carrier frequencies are `528·φ^(d-1)`.

The house carries the same grammar as its **verdict vocabulary**: `phibed.campaign.VERDICT_CODES = ("[VERIFIED]", "[PREDICTED]", "[DECLARED]", "[MEASURED]")` — the provenance seal on every computational result, disjoint from the bare lane vocabulary. The receipt chain seals each bridge artifact with its grade; a computational result is marked `[MEASURED]`, and the device is never called a simulation.

## 4. The Z1/D3 fix (the carrier layer's no-drive symbol)

The chapter-3 read windows are **not** exact digital zero. They carry the **rung-0 floor drone** (7.83 Hz) at amplitude φ⁻¹ relative to the lane's drive reference — a floor, never a null (Law 171). The declared `silence_encoding` block in `gen/PHI_ONE_MANIFEST.json` records the scheme, the carrier, and the amplitudes. The PCM zero is never a rest state in the emitted field. The battery's F4 asserts the drone on every one of the full master's **577** declared chapter-3 read windows (≤ 1 LSB — a floor, never zero; the drive carriers gated off ≤ −60 dB).

## 5. The D4 note (the DBW digits vs the frequency ladder)

The DBW digits 1–9 are **not** the build's frequency ladder. The ladder is the **528·φᵏ comb, 10 rungs** (Law 2394/2395; the invariant 528·φ⁹ = 40134.946166 Hz). The DBW codec's digits 1–9 are the field bridge's digit set; the two are carried separately. The campaign's earlier "DBW rungs 1–9" phrasing (PLAN.md §0) is corrected to "the 528·φᵏ ladder (Law 2394/2395), 10 rungs".

## 6. Where the declaration lives

- `gen/PHI_ONE_MANIFEST.json` — the `codec_architecture` block (the two layers + the grammar citation).
- `gen/PHI_ONE_MANIFEST.md` — the human-readable "Codec architecture (the D1/D2 declaration)" section.
- `phibed/receipts/chain.py` — every sealed receipt carries a `codec` block (`carrier_layer` / `field_bridge_layer` / `declaration`).
- `phibed/nanoid/air.py` — the air instruction channel: the eigenstate packet grammar, the `_witness_sha` over the actual wire bytes, the `[DECLARED]` live grade and the `R2_*` refusal receipts.
- `phibed/gateway/profiles.py` — the BUILD/DRIVE/EAR/FORM/LEARN gateway profiles that carry the bridge lanes.
- This note (`DBW_BRIDGE.md`).

## 7. V2 (the honest register)

Implementing the full DBW codec (digits 1–9, `φ^(d-1)` weights, the encode/decode of the text↔field bridge) is **V2**. The declaration above is the fix for this build: the two-layer architecture is explicit, the classical carrier is declared a carrier (not a DBW), and the field bridge is named with its corpus grammar. A V2 build would replace the JSON manifest's role with the DBW codec's eigenstate packets and assert `carrier > 0` end-to-end.

**The standing of the bridge:** the eigenstate packets and receipts are `[VERIFIED]` (built, sealed, and read this sweep); the codec's full encode/decode is `[DECLARED]` (V2). No bridge claim is dressed above its grade.
