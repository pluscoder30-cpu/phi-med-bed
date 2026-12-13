// ═══════════════════════════════════════════════════════════
// PHI-BED CONSOLE — sniffer_panel.mjs
// The Wi-Fi-sniffer panel's renderer.  A PURE function (no DOM) so it can be
// unit-tested in node (ui/tests/test_sniffer_panel.mjs).
//
// It renders ONLY the real readout the wifi ear produces:
//   * the feed source + the [RECORDED] fixture tag
//   * presence (yes/no) + confidence
//   * people count (0..N, a DECLARED HEURISTIC, +/-1)
//   * a coarse AoA/range position (AoA decimeter-class; the RSSI range
//     meter-class, EIRP-dependent)
//   * the reflector count, bitmask, certified modules
//   * the Law-189 transport decay + the FFT peaks
//   * the declared bounds (the range resolution c/2B; NO room mesh) +
//     the field-validation deferral (synthetic fixtures, not hardware)
// A DROPPED ear renders its spoken reason and NOTHING else — no invented
// reading (phibed/ears/contract.py; 05:112-115).
// ═══════════════════════════════════════════════════════════

export function escapeHtml(s) {
  return String(s).replace(/[&<>"']/g, (c) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
  }[c]));
}

function num(v, digits = 3) {
  return typeof v === 'number' ? v.toFixed(digits) : '—';
}

function orDash(v) {
  return v === null || v === undefined || v === '' ? '—' : v;
}

function snifferRows(r) {
  const s = r.sniffer || {};
  const p = s.presence || {};
  const c = s.count || {};
  const pos = s.coarse_position || {};
  const t = s.law189_transport || {};
  const fft = Array.isArray(s.fft_peaks_hz) ? s.fft_peaks_hz : [];
  const meta = s.meta || {};

  const presenceLabel = p.present === true ? 'YES' : p.present === false ? 'NO' : '—';
  const aoaLabel = pos.aoa_deg === null || pos.aoa_deg === undefined
    ? '—' : `${num(pos.aoa_deg, 1)}° ±${pos.aoa_tolerance_deg ?? '—'}°`;
  const rangeLabel = pos.range_m === null || pos.range_m === undefined
    ? '—' : `${num(pos.range_m, 2)} m ±${pos.range_tolerance_m ?? '—'} m`;
  const xyLabel = (pos.x_m === null || pos.y_m === null)
    ? '—' : `(${num(pos.x_m, 2)}, ${num(pos.y_m, 2)}) m ±${pos.position_tolerance_m ?? '—'} m`;

  // the feed source + the [RECORDED] fixture tag (the fixtures carry
  // metadata.synthetic; the label survives into the panel)
  const synthetic = meta.synthetic === true;
  const generator = meta.generator ? ` · ${escapeHtml(meta.generator)}` : '';
  const sourceLabel = `${synthetic ? '[RECORDED] ' : ''}` +
    `${escapeHtml(orDash(s.source))}${generator}`;

  return (
    `<dl class="readout">` +
    `<div class="readout-row"><dt>source</dt><dd>${sourceLabel}</dd></div>` +
    `<div class="readout-row"><dt>presence</dt><dd class="num">${presenceLabel}` +
    ` · conf ${num(p.confidence, 3)}</dd></div>` +
    `<div class="readout-row"><dt>people count</dt><dd class="num">${orDash(c.count)}` +
    ` ±${c.tolerance ?? 1} · conf ${num(c.confidence, 3)}</dd></div>` +
    `<div class="readout-row"><dt>coarse position</dt><dd class="num">aoa ${aoaLabel}` +
    ` · range ${rangeLabel}</dd></div>` +
    `<div class="readout-row"><dt>position (x, y)</dt><dd class="num">${xyLabel}</dd></div>` +
    `<div class="readout-row"><dt>reflectors (frames)</dt><dd class="num">${orDash(r.n_reflectors)}</dd></div>` +
    `<div class="readout-row"><dt>reflectors (CSI taps)</dt><dd class="num">${orDash(s.reflector_count)}</dd></div>` +
    `<div class="readout-row"><dt>bitmask</dt><dd class="num">0x${(r.bitmask ?? 0).toString(16)}</dd></div>` +
    `<div class="readout-row"><dt>certified modules</dt><dd>${(r.certified_modules || []).join(', ') || '—'}</dd></div>` +
    `<div class="readout-row"><dt>Law-189 decay @1 m</dt><dd class="num">${num(t.decay_at_1m, 6)}</dd></div>` +
    `<div class="readout-row"><dt>channel</dt><dd class="num">${t.wifi_channel_hz ? (t.wifi_channel_hz / 1e9).toFixed(1) + ' GHz' : '—'}</dd></div>` +
    `<div class="readout-row"><dt>FFT peaks</dt><dd class="num">${fft.length ? fft.map((f) => f.toFixed(1)).join(' Hz, ') + ' Hz' : '—'}</dd></div>` +
    `<div class="readout-row"><dt>range resolution c/2B</dt><dd class="num">${num(s.range_resolution_m, 2)} m</dd></div>` +
    `</dl>`
  );
}

export function snifferHtml(ears) {
  const wifi = (ears || []).find((e) => e.ear === 'wifi');
  if (!wifi) {
    return '<p class="state-line state-dim">wifi ear absent</p>';
  }
  if (wifi.status !== 'LIVE' || wifi.reading == null) {
    return (
      `<p class="state-line state-drop">DROPPED — ${escapeHtml(wifi.reason)}</p>` +
      `<p class="panel-note">the presence / people-count / coarse-position readout ` +
      `appears when a factory-certified CSI feed is present; no ambient link map ` +
      `is invented (05:112-115; Laws 171/2397).</p>`
    );
  }
  const r = wifi.reading;
  if (!r.sniffer) {
    // a LIVE reflector-counter reading WITHOUT the CSI lane configured: the
    // honest reflector/bitmask rows, and the spoken reason the CSI lane needs
    // a feed (no invented presence/count/position).
    return (
      `<dl class="readout">` +
      `<div class="readout-row"><dt>reflectors</dt><dd class="num">${orDash(r.n_reflectors)}</dd></div>` +
      `<div class="readout-row"><dt>certified frames</dt><dd class="num">${orDash(r.n_certified_frames)}</dd></div>` +
      `<div class="readout-row"><dt>bitmask</dt><dd class="num">0x${(r.bitmask ?? 0).toString(16)}</dd></div>` +
      `<div class="readout-row"><dt>certified modules</dt><dd>${(r.certified_modules || []).join(', ') || '—'}</dd></div>` +
      `</dl>` +
      `<p class="panel-note">the reflector-counter readout is present; the CSI ` +
      `lane (presence / people count / coarse position) needs a configured CSI ` +
      `feed (<code>--csi</code> / <code>PHIBED_CSI_FILE</code).</p>`
    );
  }
  const s = r.sniffer || {};
  const bounds = s.declared_bounds || {};
  const pos = s.coarse_position || {};
  const meta = s.meta || {};
  const synthetic = meta.synthetic === true;
  const syntheticTag = synthetic
    ? `<p class="panel-note"><b>[RECORDED]</b> — this readout is from a ` +
      `synthetic fixture (${escapeHtml(s.source || 'unknown source')}); it is ` +
      `not a hardware capture.</p>`
    : '';
  return (
    snifferRows(r) +
    syntheticTag +
    `<p class="panel-note">` +
    `the honest 802.11bf readout: presence + people count + a coarse AoA/range ` +
    `position. The count is a <b>declared heuristic (±${s.count?.tolerance ?? 1})</b>; ` +
    `the position is <b>meter-class, EIRP-dependent</b> ` +
    `(range ±${pos.range_tolerance_m ?? '—'} m; a passive sniffer does not know ` +
    `the AP's EIRP/TPC; the AoA is decimeter-class). ` +
    `${escapeHtml(bounds.not_provided || 'NO room mesh, NO point cloud, NO body image.')}` +
    ` ${escapeHtml(bounds.field_validation || 'tolerances are declared from synthetic fixtures; a real 802.11bf hardware capture is required for field validation.')}` +
    `</p>`
  );
}
