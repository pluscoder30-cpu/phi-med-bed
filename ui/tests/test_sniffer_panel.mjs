// ═══════════════════════════════════════════════════════════
// PHI-BED CONSOLE — tests/test_sniffer_panel.mjs
// The Wi-Fi-sniffer panel's proving test (UI_DESIGN §5.4, the lane's test (e)).
//
//   * a LIVE wifi ear with the real sniffer readout -> the panel renders the
//     presence, the people count, the coarse position, the reflector count,
//     the Law-189 decay, the FFT peaks, and the declared bounds;
//   * a DROPPED wifi ear -> the panel renders ONLY the spoken reason (no
//     invented reading);
//   * no wifi ear -> the honest "absent" line.
//
// Run:  node tests/test_sniffer_panel.mjs
// ═══════════════════════════════════════════════════════════
import assert from 'node:assert/strict';
import { snifferHtml } from '../sniffer_panel.mjs';

const LIVE = [{
  ear: 'wifi',
  status: 'LIVE',
  reason: 'wifi ear LIVE: 0 certified frames, 0 refused; CSI feed -> presence=true, count=3+/-1, aoa=30',
  reading: {
    n_reflectors: 0,
    n_certified_frames: 0,
    n_refused_frames: 0,
    bitmask: 0,
    certified_modules: ['wifi6e-ap'],
    occupancy_proxy: true,
    rate_proxy: null,
    sniffer: {
      present: true,
      presence: { present: true, variance: 0.045, baseline_variance: 4.6e-5,
                  ratio: 978.3, threshold: 2.0, method: 'temporal variance', confidence: 1.0 },
      people_count: 3,
      count: { count: 3, peaks: [{ freq_hz: 0.39, magnitude: 0.2 }], method: 'dominant motion components', tolerance: 1, confidence: 0.9 },
      coarse_position: { aoa_deg: 30.0, range_m: 2.0, x_m: 1.73, y_m: 1.0,
                         method: 'AoA + RSSI range', aoa_tolerance_deg: 10.0,
                         range_tolerance_m: 2.7, position_tolerance_m: 3.0, confidence: 1.0 },
      reflector_count: 2,
      fft_peaks_hz: [0.39, 1.56, 2.73],
      law189_transport: { decay_at_1m: 0.000006, wifi_channel_hz: 5.805e9 },
      range_resolution_m: 7.5,
      source: '[RECORDED] phibed.sniffer.record.simulate_series',
      meta: { synthetic: true, generator: 'phibed.sniffer.record.simulate_series' },
      declared_bounds: {
        not_provided: 'NO room mesh, NO point cloud, NO body image',
        field_validation: 'tolerances are declared from synthetic fixtures; a real 802.11bf hardware capture is required for field validation',
      },
    },
  },
}];

const DROPPED = [{
  ear: 'wifi',
  status: 'DROPPED',
  reason: 'no host Wi-Fi CSI / 802.11bf feed present; the wifi ear is optional and is DROPPED, not invented',
  reading: null,
}];

// 1. the LIVE readout renders the real numbers
const live = snifferHtml(LIVE);
assert.match(live, /presence/i);
assert.match(live, /YES/);
assert.match(live, /people count/i);
assert.match(live, /3\s*±1/);
assert.match(live, /30\.0°/);
assert.match(live, /2\.00 m ±2\.7 m/);
assert.match(live, /1\.73/);
assert.match(live, /reflectors \(CSI taps\)/);
assert.match(live, /0\.000006/);
assert.match(live, /0\.4 Hz, 1\.6 Hz, 2\.7 Hz/);
assert.match(live, /7\.50 m/);
assert.match(live, /NO room mesh/);
assert.match(live, /declared heuristic/);
// the feed source + the [RECORDED] fixture tag survive into the panel
assert.match(live, /<dt>source<\/dt>/);
assert.match(live, /\[RECORDED\]/);
assert.match(live, /phibed\.sniffer\.record\.simulate_series/);
// the honest range bound + the field-validation deferral are spoken
assert.match(live, /meter-class, EIRP-dependent/);
assert.match(live, /range ±2\.7 m/);
assert.match(live, /field validation/);

// 2. the DROPPED ear renders ONLY the spoken reason (no invented reading)
const dropped = snifferHtml(DROPPED);
assert.match(dropped, /DROPPED/);
assert.match(dropped, /no host Wi-Fi CSI/);
assert.doesNotMatch(dropped, /YES/);
assert.doesNotMatch(dropped, /people count/i);
assert.doesNotMatch(dropped, /coarse position/i);

// 3. no wifi ear -> the honest absent line
const absent = snifferHtml([{ ear: 'wave', status: 'LIVE', reason: 'x', reading: {} }]);
assert.match(absent, /wifi ear absent/i);

// 4. a LIVE reflector-counter reading WITHOUT the CSI lane -> the honest note
//    (the reflector rows, and the spoken reason the CSI lane needs a feed;
//    no invented presence/count/position)
const noLane = [{
  ear: 'wifi',
  status: 'LIVE',
  reason: 'wifi ear LIVE: 3 certified frames, 0 refused; bitmask 1',
  reading: { n_reflectors: 3, n_certified_frames: 3, bitmask: 1,
             certified_modules: ['wifi6e-ap'] },
}];
const noLaneHtml = snifferHtml(noLane);
assert.match(noLaneHtml, /reflectors/);
assert.match(noLaneHtml, /CSI lane/);
assert.doesNotMatch(noLaneHtml, /<dt>presence<\/dt>/);
assert.doesNotMatch(noLaneHtml, /<dt>people count<\/dt>/);
assert.doesNotMatch(noLaneHtml, /<dt>coarse position<\/dt>/);

console.log('[test_sniffer_panel] PASS (4/4) — the real readout, the DROPPED reason, the absent line, and the no-CSI-lane note');
