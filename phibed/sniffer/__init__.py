# -*- coding: utf-8 -*-
"""phibed/sniffer/ — the honest Wi-Fi sniffer lane (IEEE 802.11bf-2025).

The lane the user's vision depends on: it sniffs the Wi-Fi and shows the room.
The REAL 802.11bf capabilities are presence detection, people counting, and a
coarse position — NOT a 3D room model (UI_DESIGN §1.2: the wifi ear is a
reflector counter; CSI localization is decimeter-class (AoA) / meter-class
(RSSI range, EIRP-dependent); the range resolution is c/2B). This package
implements exactly those capabilities and nothing more.

Modules:
 * ``csi_io``  — the CSI ingestion (the ESP32 CSI toolkit format, a
      recorded t/y series, or a CSV) -> ``CsiSeries``;
 * ``estimators`` — presence (variance), people count (motion components),
      coarse position (AoA + RSSI range), each with its
      declared method and tolerance;
 * ``cir``   — the shared CIR taps / power delay profile (the room map
      and the readout both import it — weave, don't duplicate);
 * ``law189``  — the shared Law-189 transport decay + the never-zero floor
      (the room map, the readout, and the wifi ear import it);
 * ``room``  — the room map: the coherence ledger (the CIR delay spread)
      + the boundaries; ``build_room_map``;
 * ``people``  — the person targeting: the Law-190 lock-on (the resonance
      matching) + the carrier signature + the coherence
      distances, capped at ``MAX_PEOPLE``; ``lock_on`` +
      ``estimate_people``;
 * ``readout``  — the ``SnifferReadout`` (the estimators + the reflector
      count + the FFT peaks + the Law-189 transport + the room
      map + the people);
 * ``feed``  — the ``CsiFeed`` (a file re-read on every load) + the
      ``PHIBED_CSI_FILE`` env binding;
 * ``record``  — the DECLARED synthetic recorder (the proving tests'
      ground truth; labelled ``[RECORDED]``, never a capture).

The default (no CSI feed) is DROPPED with a spoken reason; the wifi ear never
invents a reading (05:112-115; Laws 171/2397).
"""
from .csi_io import (
 C_LIGHT,
 DEFAULT_CHANNEL_HZ,
 CsiFormatError,
 CsiSeries,
 load_csi,
 load_csi_file,
 parse_csi_document,
)
from .estimators import (
 COUNT_TOLERANCE,
 POSITION_AOA_TOLERANCE_DEG,
 POSITION_RANGE_TOLERANCE_M,
 POSITION_TOLERANCE_M,
 PRESENCE_ABS_THRESHOLD,
 PRESENCE_RATIO_THRESHOLD,
 CountResult,
 PresenceResult,
 PositionResult,
 estimate_count,
 estimate_presence,
 estimate_position,
)
from .readout import SnifferReadout, build_readout
from .cir import TAP_PEAK_FRACTION, cir_taps, reflector_count
from .law189 import (DECAY_LENGTH_FACTOR, FIDELITY_FLOOR, PER_LAMBDA_RETAINED,
      transport_decay)
from .room import (build_room_map, estimate_boundaries,
     estimate_coherence_transport)
from .echolocation import (
 CLUSTER_TAP_GATE,
 DEVIATION_ABS,
 DEVIATION_PEAK_FRACTION,
 DOPPLER_MATCH_FRACTION,
 MATCH_TAP_GATE,
 STATIC_CV_THRESHOLD,
 baseline_map,
 detect_sources,
 doppler,
 echo_deviation,
 echo_map,
 estimate_echolocation,
)
from .people import (
 COHERENCE_FLOOR,
 LAW190_LADDER_RUNGS,
 MAX_PEOPLE,
 estimate_people,
 ladder_rung_hz,
 law190_projection,
 lock_on,
)
from .phi_coupling import (
 DEFAULT_KAPPA,
 GROUND_CARRIER_HZ,
 KAPPA_FULL,
 phi_amplitude,
 phi_carrier,
 phi_coherence,
 phi_coupled_map,
 phi_coupling_section,
 phi_floor,
 phi_frequency,
 q_factor,
 room_ground_map,
)
from .feed import CsiFeed, feed_from_env
from .record import simulate_document, simulate_series, series_document

__all__ = [
 "CsiSeries", "CsiFormatError", "load_csi", "load_csi_file",
 "parse_csi_document", "C_LIGHT", "DEFAULT_CHANNEL_HZ",
 "PresenceResult", "CountResult", "PositionResult",
 "estimate_presence", "estimate_count", "estimate_position",
 "PRESENCE_RATIO_THRESHOLD", "PRESENCE_ABS_THRESHOLD", "COUNT_TOLERANCE",
 "POSITION_AOA_TOLERANCE_DEG", "POSITION_RANGE_TOLERANCE_M",
 "POSITION_TOLERANCE_M", "DEFAULT_CHANNEL_HZ",
 "SnifferReadout", "build_readout",
 "TAP_PEAK_FRACTION", "cir_taps", "reflector_count",
 "DECAY_LENGTH_FACTOR", "FIDELITY_FLOOR", "PER_LAMBDA_RETAINED",
 "transport_decay",
 "build_room_map", "estimate_boundaries", "estimate_coherence_transport",
 "echo_map", "baseline_map", "echo_deviation", "doppler",
 "estimate_echolocation", "detect_sources", "DEVIATION_ABS",
 "DEVIATION_PEAK_FRACTION", "MATCH_TAP_GATE", "CLUSTER_TAP_GATE",
 "STATIC_CV_THRESHOLD", "DOPPLER_MATCH_FRACTION",
 "COHERENCE_FLOOR", "MAX_PEOPLE", "estimate_people", "ladder_rung_hz",
 "law190_projection", "lock_on",
 "DEFAULT_KAPPA", "KAPPA_FULL", "GROUND_CARRIER_HZ", "q_factor",
 "phi_amplitude", "phi_frequency", "phi_coherence", "phi_floor",
 "phi_carrier", "room_ground_map", "phi_coupled_map",
 "phi_coupling_section",
 "CsiFeed", "feed_from_env",
 "simulate_series", "simulate_document", "series_document",
]
