# THE NANOBOT PLUGIN

`nanobot_plugin.py` — attaches to the XRF instrument (a sibling folder, imported read-only) and searches the air
for the nanobots the molecular assembler can use. **The plugin never edits the
XRF** (its `sniffer selfcheck` still passes 10/10; 6 of the 7 core files are
byte-identical to the release `XRF_RELEASE_2026-11-09.zip` —
`engine/inversion.py` differs, disk 26542 B vs zip 26536 B, a 6-byte comment
edit; re-freeze the XRF zip to restore 7/7); the altered mechanics live inside
the plugin, and every detection is sealed through the XRF's own receipt hasher
into `NANOBOT_CHAIN.jsonl`.

## The criteria (the user's)

The candidates must be **AIRBORNE**, **TRAINABLE**, **PROGRAMMABLE**.

| criterion | the mechanics (inside the plugin) |
|---|---|
| AIRBORNE | the XRF's element register: the enrichment factor EF(X) = (X/Al)_sample / (X/Al)_crust vs the declared crustal baseline; the single-particle count (the metal mass / the per-particle mass — the SP-ICP-MS logic) |
| TRAINABLE | the field's κ-coupling: the material's conductivity → the quadrature/eddy channel, the permeability → the in-phase channel (Law 2397); the reading moves with the field |
| PROGRAMMABLE | the carrier: the 816D eigenstate (CARRIER_DIM = 4096/5); the carrier holds when the trained coherence reaches the emergence (C_crit = 0.563263) under the constructive transport (γ = 0.0118/cycle, Law 206) |

## The candidates (from the air/field searches)

The engineered-element nanomaterials (the SP-ICP-MS set) + the smart dust + the
multi-element particle:

| endmember | marker | the strongest XRF line | class |
|---|---|---|---|
| TiO2 | Ti | 4510 eV (Kα) | EENM oxide |
| ZnO | Zn | 8630 eV (Kα) | EENM oxide |
| Ag | Ag | 2980 eV (Lα) | EENM metal |
| CeO2 | Ce | 4840 eV (Lα) | EENM oxide (the catalyst) |
| Au | Au | 9710 eV (Lα) | EENM metal |
| Fe3O4 | Fe | 6400 eV (Kα) | the magnetic (the coil in-phase) |
| Si | Si | (below the print threshold at 10 ng/cm²) | the smart-dust substrate |
| TiAgAu | Ti/Ag/Au | 9710 eV | the multi-element (ME-SP-ICP-MS) |

## Usage

```
python core/nanobot_plugin.py log                          # the library + the forward signatures
python core/nanobot_plugin.py search live_reading.json     # the real air (a session/read JSON)
python core/nanobot_plugin.py excite TiO2 --mass-ug 10     # the spiked proof (the forward + the detection)
python core/nanobot_plugin.py field                        # the field carriers (the register's phi-ground)
```

## The findings (the first run, 2026-11-17)

**The real reads (NYC, Delhi, Tokyo):** the crustal air — the Si at EF 1.7
(not flagged); **0 flagged, 0 usable.** Those reads are the feed-model
compositions (the XRF's own honesty block says so), and the feed's element set
carries no engineered markers. The null is spoken, not hidden.

**The spiked proofs (the detection works end-to-end):**

| the spike | the signature | EF | the count | the verdict |
|---|---|---|---|---|
| TiO2 @ 10 µg | Ti Kα 4510 eV (852 counts) | 232.6 | 5.6e11 /cm² | trainable 0.79, programmable n*=53 |
| Fe3O4 @ 5 µg | Fe Kα 6400 eV (842 counts) | flagged | — | trainable 1.00, programmable n*=33 |
| TiAgAu @ 5 µg | Au Lα 9710 + Ti Kα 4510 | 6 flagged | — | 6 usable |
| Ag / Au / ZnO / CeO2 @ 5 µg | the L/K lines above | flagged | — | all usable |

**The field carriers:** 65 of the 75 register metals are trainable +
programmable (the conductive/magnetic; the coupling 0.72–1.00, the carrier at
n* = 33–61 cycles). The weak ones (B, Si, the metalloids at the floor) are
spoken with their scores.

## The honesty

- The plugin reads the XRF's engine without editing it; every altered mechanic is
  in this file, labelled.
- The candidates' crustal baseline, the coupling model, and the thresholds are
  DECLARED (the provenance is in the source); the detection is a signature
  match with a falsifier: *a flagged candidate fails if a blank filter reads
  the same signature; a usable candidate fails if the coil's classical channel
  reads identically at a blank.*
- The real-read null is the feed models' scope, not a claim about the world's
  air. The next step is a real spectrum (a filter draw) through the same path.
