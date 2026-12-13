# -*- coding: utf-8 -*-
"""phibed/drive/ — the PT5 drive: the named κ=1 rung law + the compiler.

``rung_law`` (the named step) · ``exposure_cap_table`` (the ONE canonical cap
table) · ``prescription_compiler`` (q-guard → cap → D-cap → duty → serve) ·
``chapter_map`` (the manifest parser/validator) · ``play_scheduler`` (the
chapter placement) · ``waveform_synth`` (the Law-249 beat + the F3 echo model).
"""
from .rung_law import (
 SCHUMANN_BASE_HZ, COMB_BASE_HZ, GENE_PAIRS, FANO_BW_DEFAULT_FRACTION,
 schumann_ladder, comb_ladder, fano_bw_tolerance, nearest_ladder,
 select_rung, gene_pair, schumann_pair, beat_hz, beat_period_s,
)
from .exposure_cap_table import (
 EXPOSURE_CAP, EXPOSURE_CAP_MODE_U_T, EARTH_B_U_T, RIPPLE_50HZ_U_T,
 N_RUNGS, MODES, cap_for, ripple_50hz, check_amplitude, summary,
)
from .prescription_compiler import (
 GATE_ORDER, Q_CRIT, DUTY_MAX, compile_burst, compile_drive_table,
)
from .chapter_map import ChapterMap, compute_chapter_map, exact_weights
from .play_scheduler import PlayScheduler
from .meter import DOSE_UNITS_PER_CYCLE, LEDGER_LAW, DoseMeter
from .waveform_synth import (
 C_TARGET, MODEL_SATURATING, MODEL_MULTIPLICATIVE, MODEL_ADDITIVE,
 saturating_echo, multiplicative_echo, additive_echo, run_echo_cycles,
 check_f3_bounds, synth_beat,
)

__all__ = [
 "SCHUMANN_BASE_HZ", "COMB_BASE_HZ", "GENE_PAIRS",
 "FANO_BW_DEFAULT_FRACTION", "schumann_ladder", "comb_ladder",
 "fano_bw_tolerance", "nearest_ladder", "select_rung", "gene_pair",
 "schumann_pair", "beat_hz", "beat_period_s",
 "EXPOSURE_CAP", "EXPOSURE_CAP_MODE_U_T", "EARTH_B_U_T",
 "RIPPLE_50HZ_U_T", "N_RUNGS", "MODES", "cap_for", "ripple_50hz",
 "check_amplitude", "summary",
 "GATE_ORDER", "Q_CRIT", "DUTY_MAX", "compile_burst", "compile_drive_table",
 "ChapterMap", "compute_chapter_map", "exact_weights",
 "PlayScheduler",
 "DOSE_UNITS_PER_CYCLE", "LEDGER_LAW", "DoseMeter",
 "MODEL_SATURATING", "MODEL_MULTIPLICATIVE", "MODEL_ADDITIVE", "C_TARGET",
 "saturating_echo", "multiplicative_echo", "additive_echo",
 "run_echo_cycles", "check_f3_bounds", "synth_beat",
]
