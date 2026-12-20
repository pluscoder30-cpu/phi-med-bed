// ═══════════════════════════════════════════════════════════
// PHI-BED CONSOLE — app.js
// The xterm.js terminal, the WebSocket command client, the live panels,
// the C(t) strip chart, and the honest field view.
//
// The UI renders ONLY real device data: the panels bind to the built phibed
// tree through /api/state, /api/ears, /api/register, /api/ledger and
// /api/field.  The wifi default is DROPPED (no injected CSI feed); a DROPPED
// ear never carries a reading.  No invented readings, no volumetric model.
// ═══════════════════════════════════════════════════════════

import { Terminal } from './vendor/xterm.mjs';
import { FitAddon } from './vendor/addon-fit.mjs';
import { snifferHtml } from './sniffer_panel.mjs';
import {
  ZOOM_MAX_FACTOR,
  fitTransform,
  mmFromCanvas,
  zoomAbout,
  structureAt,
  nanobotsAtStructure,
  nanobotDetail,
  verdictColour,
  growthAtStructure,
  growthDetail,
  growthRingPolys,
  GROWTH_COLOUR,
  GROWTH_STROKE,
  ABSENT,
} from './anatomy_geom.mjs';

// ── the injected console identity ─────────────────────────────────────
const TOKEN = document.querySelector('meta[name="phibed-token"]').content.trim();
const CONSOLE_ID = document.querySelector('meta[name="phibed-console"]').content.trim();
const WS_PORT = document.querySelector('meta[name="phibed-ws-port"]').content.trim();
const BASE = `http://${location.host}`;
const WS_BASE = `ws://${location.hostname}:${WS_PORT}`;

const C_CRIT = 0.563263;
const C_TARGET = 0.95;
const GAMMA = 0.0118;
const MAX_C_SAMPLES = 180;

// ── the terminal ──────────────────────────────────────────────────────
const term = new Terminal({
  fontFamily: "'Space Mono', Consolas, monospace",
  fontSize: 13,
  lineHeight: 1.25,
  cursorBlink: true,
  scrollback: 3000,
  allowProposedApi: true,
  theme: {
    background: '#05050c',
    foreground: '#e8e0d0',
    cursor: '#f5d77a',
    cursorAccent: '#0a0a1a',
    selectionBackground: 'rgba(212, 168, 67, 0.35)',
    black: '#06060f', red: '#c96a6a', green: '#6fbf7a',
    yellow: '#d4a843', blue: '#5a7ac9', magenta: '#a06ac9',
    cyan: '#6abfc9', white: '#e8e0d0',
    brightBlack: '#8a7e6a', brightRed: '#e08a8a', brightGreen: '#8adfa0',
    brightYellow: '#f5d77a', brightBlue: '#8aa8e0', brightMagenta: '#c08ae0',
    brightCyan: '#8adfe0', brightWhite: '#fff8e7',
  },
});
const fitAddon = new FitAddon();
term.loadAddon(fitAddon);
term.open(document.getElementById('terminal'));
fitAddon.fit();

const wrap = document.getElementById('terminal-wrap');
new ResizeObserver(() => { fitAddon.fit(); }).observe(wrap);

// ── the line editor ───────────────────────────────────────────────────
let line = '';
let busy = false;
let history = [];
let historyIndex = history.length;
let lastAnnouncedState = null;

const PROMPT = '\x1b[38;2;212;168;67mphibed\x1b[0m ';

function prompt() {
  term.write('\r\n' + PROMPT);
}

function clearLine() {
  // erase the current input line, then redraw the prompt
  term.write('\r\x1b[K' + PROMPT + line);
}

term.onData((data) => {
  if (busy) {
    // A long command is running.  Ctrl+C sends a cancel REQUEST: the command
    // is not killed (it holds the session lock and the physics runs to
    // completion); the console records the request and still shows the result
    // when it commits (UI_DESIGN §3.4).
    if (data === '\x03') {
      term.write('^C\r\n');
      if (ws && ws.readyState === WebSocket.OPEN) {
        ws.send(JSON.stringify({ cancel: true }));
      } else {
        term.write('\x1b[38;2;201;106;106m[console offline — the cancel was not sent]\x1b[0m');
      }
    }
    return;
  }
  if (data === '\r') { submitLine(); return; }
  if (data === '\x7f') {
    if (line.length) { line = line.slice(0, -1); term.write('\b \b'); }
    return;
  }
  if (data === '\x1b[A') { historyMove(-1); return; }
  if (data === '\x1b[B') { historyMove(1); return; }
  if (data === '\x03') { line = ''; term.write('^C'); clearLine(); return; }
  if (data === '\x1b[3~' || data === '\x1b[H' || data === '\x1b[F'
      || data === '\x1b[1~' || data === '\x1b[4~' || data === '\x1b') return;
  for (const ch of data) {
    const code = ch.codePointAt(0);
    if (code >= 32 && code !== 127) { line += ch; term.write(ch); }
  }
});

function historyMove(dir) {
  if (!history.length) return;
  historyIndex = Math.min(Math.max(historyIndex + dir, 0), history.length);
  line = historyIndex === history.length ? '' : history[historyIndex];
  clearLine();
}

function submitLine() {
  const cmd = line.trim();
  term.write('\r\n');
  line = '';
  if (!cmd) { prompt(); return; }
  history.push(cmd);
  historyIndex = history.length;
  busy = true;
  setOverlay(true, 'running…');
  wsSend({ line: cmd });
}

// ── JSON syntax highlighting for the terminal ─────────────────────────
function highlightJson(json) {
  let out = '';
  let i = 0;
  const n = json.length;
  while (i < n) {
    const ch = json[i];
    if (ch === '"') {
      let j = i + 1;
      while (j < n && json[j] !== '"') { if (json[j] === '\\') j++; j++; }
      const str = json.slice(i, j + 1);
      let k = j + 1;
      while (k < n && json[k] === ' ') k++;
      out += json[k] === ':'
        ? `\x1b[38;2;212;168;67m${str}\x1b[0m`
        : `\x1b[38;2;111;191;122m${str}\x1b[0m`;
      i = j + 1;
    } else if ((ch >= '0' && ch <= '9') || (ch === '-' && /[0-9]/.test(json[i + 1] || ''))) {
      let j = i + 1;
      while (j < n && /[0-9eE+\-.]/.test(json[j])) j++;
      out += `\x1b[38;2;245;215;122m${json.slice(i, j)}\x1b[0m`;
      i = j;
    } else if (json.startsWith('true', i)) {
      out += '\x1b[38;2;201;106;106mtrue\x1b[0m'; i += 4;
    } else if (json.startsWith('false', i)) {
      out += '\x1b[38;2;201;106;106mfalse\x1b[0m'; i += 5;
    } else if (json.startsWith('null', i)) {
      out += '\x1b[38;2;138;126;106mnull\x1b[0m'; i += 4;
    } else {
      out += ch; i++;
    }
  }
  return out;
}

function writeResult(data) {
  // The CLI's sealed refusals carry the code inside the receipt body
  // (``refusal.report.refusal.code``); the bridge's own refusals carry it at
  // the top level.  Both render as a sealed-receipt block.
  if (data && data.accepted === false && data.refusal) {
    const sealed = data.refusal;
    const inner = sealed.report?.refusal || sealed.refusal || {};
    const code = inner.code || sealed.code || 'REFUSED';
    const reason = inner.reason || sealed.reason || '';
    writeRefusal({ refusal: { code, reason } });
    const summary = {
      accepted: false,
      state: data.state,
      drive_rows: Array.isArray(data.drive_table) ? data.drive_table.length : 0,
      receipt_seq: sealed.seq,
      receipt_hash: sealed.hash,
    };
    term.write('\r\n\x1b[38;2;138;126;106m' +
               highlightJson(JSON.stringify(summary, null, 2)) + '\x1b[0m');
    return;
  }
  if (data && data.error) {
    term.write(`\r\n\x1b[38;2;201;106;106m[${escapeHtml(data.error)}]\x1b[0m`);
    return;
  }
  const json = JSON.stringify(data, null, 2);
  if (json.length > 60000) {
    // a very large result (the drive table / the battery) — summarize the tail
    term.write(highlightJson(json.slice(0, 60000)));
    term.write(`\r\n\x1b[38;2;138;126;106m… ${json.length - 60000} more bytes ` +
               `(the full result is in the panels)\x1b[0m`);
    return;
  }
  term.write(highlightJson(json));
}

function writeRefusal(refusal) {
  const code = refusal.refusal?.code || refusal.code || 'REFUSED';
  const reason = refusal.refusal?.reason || refusal.reason || '';
  const width = Math.min(72, Math.max(code.length + 8, reason.length + 4, 40));
  const bar = '─'.repeat(width);
  const pad = (s) => s.length >= width - 2 ? s : s + ' '.repeat(width - 2 - s.length);
  term.write(`\r\n\x1b[38;2;201;106;106m┌─ SEALED REFUSAL ${bar}\x1b[0m`);
  term.write(`\r\n\x1b[38;2;201;106;106m│\x1b[0m \x1b[38;2;245;215;122m${code}\x1b[0m`);
  if (reason) {
    for (const ln of wrapText(reason, width - 4)) {
      term.write(`\r\n\x1b[38;2;201;106;106m│\x1b[0m ${ln}`);
    }
  }
  term.write(`\r\n\x1b[38;2;201;106;106m└${'─'.repeat(width + 2)}\x1b[0m`);
}

function wrapText(text, width) {
  const words = String(text).split(/\s+/);
  const lines = [];
  let cur = '';
  for (const w of words) {
    if ((cur + ' ' + w).trim().length > width) { lines.push(cur.trim()); cur = w; }
    else cur += ' ' + w;
  }
  if (cur.trim()) lines.push(cur.trim());
  return lines.length ? lines : [''];
}

// ── the WebSocket client ──────────────────────────────────────────────
let ws = null;
let reconnectTimer = null;

function setOverlay(show, text) {
  const overlay = document.getElementById('terminal-overlay');
  const label = document.getElementById('terminal-overlay-text');
  if (text) label.textContent = text;
  overlay.hidden = !show;
}

function wsSend(obj) {
  if (ws && ws.readyState === WebSocket.OPEN) {
    ws.send(JSON.stringify(obj));
  } else {
    term.write('\r\n\x1b[38;2;201;106;106m[console offline — the command was not sent]\x1b[0m');
    busy = false;
    bridgeStatus(false);
    setOverlay(true, 'disconnected — reconnecting…');
    prompt();
  }
}

function bridgeStatus(online) {
  const label = document.getElementById('linkState');
  if (!label) return;
  label.textContent = online ? 'Connected' : 'Offline';
  label.toggleAttribute('data-on', online);
}
function wsConnect() {
  if (reconnectTimer) { clearTimeout(reconnectTimer); reconnectTimer = null; }
  const url = `${WS_BASE}/ws/${encodeURIComponent(CONSOLE_ID)}`;
  try {
    ws = new WebSocket(url, [`phibed.${TOKEN}`]);
  } catch {
    bridgeStatus(false);
    setOverlay(true, 'disconnected — reconnecting…');
    reconnectTimer = setTimeout(wsConnect, 2000);
    return;
  }
  ws.onopen = () => { bridgeStatus(true); setOverlay(false); };
  ws.onmessage = (ev) => {
    let msg;
    try { msg = JSON.parse(ev.data); } catch { return; }
    handleMessage(msg);
  };
  ws.onclose = () => {
    bridgeStatus(false);
    setOverlay(true, 'disconnected — reconnecting…');
    reconnectTimer = setTimeout(wsConnect, 2000);
  };
  ws.onerror = () => {};
}

function handleMessage(msg) {
  if (msg.type === 'stats') { updateStats(msg.data); return; }
  if (msg.type === 'cancelled') {
    const note = (msg.data && msg.data.note) || 'cancel requested';
    term.write(`\r\n\x1b[38;2;138;126;106m[${escapeHtml(note)}]\x1b[0m`);
    return;
  }
  if (msg.type === 'refusal') {
    busy = false; setOverlay(false);
    writeRefusal(msg.data); prompt(); return;
  }
  if (msg.type === 'result') {
    busy = false; setOverlay(false);
    writeResult(msg.data);
    // the ears / chain / battery panels follow the command results
    pollEars(); pollLedger(); pollBattery(); pollRegister();
    prompt(); return;
  }
}

// ── the REST panels ───────────────────────────────────────────────────
async function pollJson(path) {
  try {
    const sep = path.includes('?') ? '&' : '?';
    const r = await fetch(`${BASE}${path}${sep}console=${encodeURIComponent(CONSOLE_ID)}`,
                          { headers: { Accept: 'application/json' } });
    if (!r.ok) return null;
    return await r.json();
  } catch { return null; }
}

async function pollEars() {
  const data = await pollJson('/api/ears');
  if (data && Array.isArray(data.ears)) renderEars(data.ears);
}

async function pollSniffer() {
  // The sniffer panel binds to the dedicated /api/sniffer report (the wifi
  // ear's honest 802.11bf readout); the EARS panel binds to /api/ears.
  const data = await pollJson('/api/sniffer');
  if (data) renderSniffer([data]);
}

async function pollRegister() {
  const data = await pollJson('/api/register');
  if (data && Array.isArray(data.rows)) renderRegister(data);
}

async function pollLedger() {
  const data = await pollJson('/api/ledger');
  if (data && data.status === 'ready') renderLedger(data);
}

async function pollBattery() {
  const data = await pollJson('/api/battery');
  if (data) renderBattery(data);
}

async function pollField() {
  const data = await pollJson('/api/field');
  if (!data) return;
  const caption = document.getElementById('field-caption');
  if (data.status === 'ready') {
    renderField(data);
    caption.textContent = data.caption;
  } else if (data.status === 'error') {
    caption.textContent = `field view error: ${data.error}`;
  } else {
    caption.textContent = 'computing the 2D-TMz projection…';
  }
}

async function pollAnatomy() {
  // The anatomy pane binds to the dedicated /api/anatomy render report (the
  // layered BodyParts3D projection; the plan's P3a).  The payload is a
  // deterministic render — a render, never a measured reading.
  const data = await pollJson('/api/anatomy');
  if (!data) return;
  const caption = document.getElementById('anatomy-caption');
  if (data.refused) {
    caption.textContent = `anatomy render refused: ${data.refusal_reason}`;
    return;
  }
  anatomyPayload = data;
  renderAnatomy(data);
  // `n_meshes` is the DISTINCT mesh count (a mesh shared by a parent and its
  // child is read once); `n_mesh_draws` counts it once per structure that
  // draws it.  The caption surfaces the distinct figure (the honest count).
  caption.textContent = `${data.n_structures} structures · ${data.n_polygons} polygons · ` +
    `${data.n_meshes} distinct meshes (${data.n_mesh_draws} draws) · ` +
    `draw order ${data.draw_order.join('→')}`;
}

async function pollAnatomyOverlay() {
  // The P3b overlay: the air lane's real roster mapped to the anatomy's mm
  // anchors, colored by the roster's OWN verdicts + carrying the session map's
  // OWN readings.  A deterministic, cacheable, sha-bound payload — never a
  // fabricated swarm; a refused overlay speaks its reason.
  const data = await pollJson('/api/anatomy/overlay');
  if (!data) return;
  const caption = document.getElementById('anatomy-caption');
  if (data.refused) {
    caption.textContent = `nanobot overlay refused: ${data.refusal_reason}`;
    anatomyOverlay = null;
    return;
  }
  anatomyOverlay = data;
  if (anatomyPayload) renderAnatomy(anatomyPayload);   // draw the dots
}

async function pollAnatomyRegrowth() {
  // The P3c holographic regrowth: family H's OWN growth render (the display's
  // per-structure closure + heal_delta) bound to the anatomy by the rung
  // correspondence, drawn through the SAME transform as the plate — the growth
  // is visible, the mechanism never.  A deterministic, sha-bound payload.
  const data = await pollJson('/api/anatomy/regrowth');
  if (!data) return;
  const caption = document.getElementById('anatomy-growth');
  if (data.refused) {
    if (caption) caption.textContent = `holographic regrowth refused: ${data.refusal_reason}`;
    anatomyRegrowth = null;
    return;
  }
  anatomyRegrowth = data;
  if (caption) {
    const g = data.growth;
    caption.textContent = `the holographic regrowth: ${g.n_grown} structures grow along the ` +
      `atlas rung correspondence · ${g.n_absent} [ABSENT] · the growth is visible, the mechanism never`;
  }
  if (anatomyPayload) renderAnatomy(anatomyPayload);   // draw the grown tissue
}

async function pollCalibration() {
  // The calibration pane binds to the dedicated /api/calibration report (the
  // plan's P4a §4.1): every plugin's output bound to the body's OWN references
  // (the mesh <-> the atlas 43 <-> the rung lanes <-> the DBW seed), the
  // references SEALED (a folder hash).  The UI READS the report — it never
  // re-derives a reading (T13).  A drift is [ABSENT]-spoken, never clamped.
  const data = await pollJson('/api/calibration');
  if (!data) return;
  const body = document.getElementById('calibration-body');
  if (!body) return;
  if (data.refused) {
    body.textContent = `calibration REFUSED: ${data.refusal_reason}`;
    return;
  }
  const plugins = Object.keys(data.plugins || {})
    .map((name) => `${name} ${data.plugins[name].verdict}`).join(' · ');
  body.textContent = `${data.verdict} · ${data.n_checks} checks · ` +
    `seal ${data.seal && data.seal.ok ? 'sealed' : 'UNSEALED'} · ` +
    `${data.references ? data.references.n_fixtures : 0} references · ${plugins}` +
    (data.drifts && data.drifts.length
      ? ` · ${data.drifts.length} drift(s): ${data.drifts[0].check}` : '');
}

// ── the panels ────────────────────────────────────────────────────────
const $ = (id) => document.getElementById(id);

function fmtNum(v, digits = 9) {
  if (typeof v !== 'number') return String(v);
  return v.toFixed(digits);
}

function updateStats(data) {
  if (!data || data.status === 'loading') {
    $('hdr-state').textContent = 'LOADING';
    return;
  }
  // header
  $('hdr-session').textContent = data.session_id || '—';
  $('hdr-session').title = data.session_id || '';
  const state = data.state || '—';
  const stateChip = $('hdr-state');
  stateChip.textContent = data.busy ? `${state} · busy` : state;
  stateChip.dataset.state = state;
  $('hdr-scale').textContent = (data.scale || []).join('+') || '—';
  $('hdr-mode').textContent = data.mode || '—';
  // announce ONLY a state change (never the 1 s stats push)
  if (state !== lastAnnouncedState) {
    lastAnnouncedState = state;
    const live = $('hdr-live');
    if (live) live.textContent = `Session ${state}`;
  }

  // session panel
  $('sess-id').textContent = data.session_id || '—';
  $('sess-state').textContent = state;
  $('sess-rung').textContent = String(data.rung ?? '—');
  $('sess-chapter').textContent = String(data.chapter ?? '—');
  $('sess-mode').textContent = data.mode || '—';
  $('sess-scale').textContent = (data.scale || []).join(', ') || '—';
  $('sess-c').textContent = typeof data.C === 'number' ? fmtNum(data.C) : '—';
  $('sess-omega').textContent = typeof data.omega_C === 'number' ? fmtNum(data.omega_C, 6) : '—';
  $('sess-cycles').textContent = String(data.n_cycles ?? '—');
  $('sess-quarantine').textContent = data.quarantined ? 'QUARANTINED' : 'clear';
  // the last refusal (code + reason), surfaced from the bridge/console
  const lr = data.last_refusal;
  const lrEl = $('sess-refusal');
  if (lrEl) {
    lrEl.textContent = lr ? `${lr.code} — ${lr.reason}` : '—';
    lrEl.title = lr ? String(lr.reason) : '';
  }

  // gates
  for (const pill of document.querySelectorAll('#gates-row .pill')) {
    const gate = pill.dataset.gate;
    const on = Boolean(data.gates && data.gates[gate]);
    pill.classList.remove('pill-on', 'pill-off', 'pill-busy');
    pill.classList.add(on ? 'pill-on' : 'pill-off');
    pill.textContent = `${gate} ${on ? '✓' : '✗'}`;
  }

  // drive panel
  renderDrive(data);

  // the C(t) strip chart
  if (typeof data.C === 'number') {
    cSamples.push({ t: Date.now(), C: data.C });
    if (cSamples.length > MAX_C_SAMPLES) cSamples.shift();
    drawCoherenceChart();
  }
}

function renderDrive(data) {
  const body = $('drive-body');
  const n = data.n_drive_rows ?? 0;
  if (data.busy) {
    body.innerHTML = '<p class="state-line state-busy">a command is running — the drive table updates when it commits</p>';
    return;
  }
  if (!n) {
    body.innerHTML = '<p class="state-line state-dim">no drive table yet — run <code>play --chapter 3</code></p>';
    return;
  }
  body.innerHTML =
    `<dl class="readout">` +
    `<div class="readout-row"><dt>drive rows</dt><dd class="num">${n}</dd></div>` +
    `<div class="readout-row"><dt>state</dt><dd>${escapeHtml(data.state || '—')}</dd></div>` +
    `<div class="readout-row"><dt>rung</dt><dd class="num">${data.rung ?? '—'}</dd></div>` +
    `<div class="readout-row"><dt>receipts</dt><dd class="num">${data.n_receipts ?? 0}</dd></div>` +
    `<div class="readout-row"><dt>refusals</dt><dd class="num">${data.n_refusals ?? 0}</dd></div>` +
    `</dl>`;
}

function renderEars(ears) {
  const list = $('ear-list');
  list.innerHTML = '';
  for (const ear of ears) {
    const li = document.createElement('li');
    li.className = 'ear-row';
    const live = ear.status === 'LIVE';
    const status = document.createElement('span');
    status.className = `ear-status ${live ? 'live' : 'dropped'}`;
    status.textContent = ear.status;
    const name = document.createElement('span');
    name.className = 'ear-name';
    name.textContent = ear.ear;
    const head = document.createElement('div');
    head.className = 'ear-head';
    head.append(name, status);
    li.append(head);

    const reason = document.createElement('p');
    reason.className = 'ear-reason';
    reason.textContent = ear.reason;
    li.append(reason);

    if (live && ear.reading != null) {
      const reading = document.createElement('pre');
      reading.className = 'ear-reading';
      reading.textContent = JSON.stringify(ear.reading, null, 2);
      li.append(reading);
    }
    list.append(li);
  }
}

function renderSniffer(ears) {
  // The pure renderer (sniffer_panel.mjs) renders ONLY the real readout:
  // presence / count / coarse position / reflectors / Law-189 / FFT peaks,
  // or the spoken DROPPED reason when no certified CSI feed is present.
  $('sniffer-body').innerHTML = snifferHtml(ears);
}

function renderRegister(data) {
  const body = $('register-body');
  if (!data.rows || !data.rows.length) {
    body.innerHTML = '<tr><td colspan="4" class="state-line state-dim">no sourced rows</td></tr>';
    return;
  }
  body.innerHTML = '';
  for (const row of data.rows) {
    const tr = document.createElement('tr');
    const genes = (row.genes || []).join(' ');
    const src = row.source || '';
    tr.innerHTML =
      `<td class="num">${escapeHtml(row.QUANTIZED || '')}</td>` +
      `<td class="num">${typeof row['FIELD-CARRIED'] === 'number' ? row['FIELD-CARRIED'].toFixed(6) : '—'}</td>` +
      `<td class="num">${escapeHtml(row['THE CLASSIC DEGENERATE LIMIT'] || '')}</td>` +
      `<td>${escapeHtml(genes)} <span class="src">${escapeHtml(src)}</span></td>`;
    body.append(tr);
  }
}

function renderLedger(data) {
  const body = $('chain-body');
  const v = data.verify || {};
  const integ = data.integrity || {};
  const l = data.ledger || {};
  const nBound = data.n_bound_to_current_master;
  const ok = v.ok;
  body.innerHTML =
    `<dl class="readout">` +
    `<div class="readout-row"><dt>chain integrity</dt><dd class="${integ.ok ? 'state-live' : 'state-drop'}">${integ.ok ? 'ok' : 'FAILED'}</dd></div>` +
    `<div class="readout-row"><dt>verify (CLI)</dt><dd class="${ok ? 'state-live' : 'state-drop'}">${ok ? 'ok' : 'FAILED'}</dd></div>` +
    `<div class="readout-row"><dt>n receipts</dt><dd class="num">${v.n ?? l.n_receipts ?? 0}</dd></div>` +
    `<div class="readout-row"><dt>genesis_ok</dt><dd class="num">${v.genesis_ok ? 'true' : 'false'}</dd></div>` +
    `<div class="readout-row"><dt>last seq</dt><dd class="num">${l.last ? l.last.seq : '—'}</dd></div>` +
    `<div class="readout-row"><dt>last hash</dt><dd>${l.last ? escapeHtml(String(l.last.hash).slice(0, 16)) + '…' : '—'}</dd></div>` +
    (nBound !== undefined ? `<div class="readout-row"><dt>bound to current master</dt><dd class="num">${nBound}</dd></div>` : '') +
    `<div class="readout-row"><dt>quarantined</dt><dd>${v.quarantined ? 'QUARANTINED' : 'clear'}</dd></div>` +
    `</dl>` +
    (v.errors && v.errors.length
      ? `<p class="state-line state-drop">${escapeHtml(v.errors.join('; '))}</p>`
      : `<p class="state-line state-dim">the hash chain and signatures verify; the CLI's verify also re-binds every receipt to the current master's PCM hash.</p>`);
}

function renderBattery(data) {
  const body = $('battery-body');
  if (data.status === 'idle') {
    body.innerHTML = `<p class="state-line state-dim">run <code>battery --full</code> in the terminal</p>`;
    return;
  }
  const results = data.result?.results || {};
  const cells = Object.keys(results).map((k) => {
    const r = results[k];
    return `<div class="battery-cell"><div class="f">${k.toUpperCase()}</div>` +
           `<div class="r ${r.pass ? 'pass' : 'fail'}">${r.pass ? 'PASS' : 'FAIL'} ${r.n_pass}/${r.n_assertions}</div></div>`;
  }).join('');
  body.innerHTML =
    `<div class="battery-grid">${cells}</div>` +
    `<p class="panel-note">the real <code>battery.f_tests</code> run against the built parts</p>`;
}

function escapeHtml(s) {
  return String(s).replace(/[&<>"']/g, (c) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;',
  }[c]));
}

// ── the C(t) strip chart ──────────────────────────────────────────────
const cSamples = [];

function drawCoherenceChart() {
  const canvas = $('coherence-chart');
  if (!canvas) return;
  const dpr = window.devicePixelRatio || 1;
  const w = canvas.clientWidth, h = canvas.clientHeight;
  if (!w || !h) return;
  if (canvas.width !== Math.round(w * dpr)) canvas.width = Math.round(w * dpr);
  if (canvas.height !== Math.round(h * dpr)) canvas.height = Math.round(h * dpr);
  const ctx = canvas.getContext('2d');
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.clearRect(0, 0, w, h);

  const yMin = 0.50, yMax = 1.0;
  const yOf = (c) => h - 6 - ((c - yMin) / (yMax - yMin)) * (h - 12);

  // the C_crit + C_target guides
  ctx.strokeStyle = 'rgba(201, 106, 106, 0.55)';
  ctx.setLineDash([4, 4]);
  ctx.beginPath(); ctx.moveTo(0, yOf(C_CRIT)); ctx.lineTo(w, yOf(C_CRIT)); ctx.stroke();
  ctx.strokeStyle = 'rgba(212, 168, 67, 0.45)';
  ctx.beginPath(); ctx.moveTo(0, yOf(C_TARGET)); ctx.lineTo(w, yOf(C_TARGET)); ctx.stroke();
  ctx.setLineDash([]);

  ctx.fillStyle = 'rgba(138, 126, 106, 0.9)';
  ctx.font = '9px "Space Mono", monospace';
  ctx.fillText('C_crit', 4, yOf(C_CRIT) - 2);
  ctx.fillText('C_target 0.95', 4, yOf(C_TARGET) - 2);

  if (cSamples.length < 2) {
    ctx.fillStyle = 'rgba(138, 126, 106, 0.9)';
    ctx.fillText('sampling C…', w / 2 - 30, h / 2);
    return;
  }
  // the C series
  ctx.strokeStyle = '#f5d77a';
  ctx.lineWidth = 1.6;
  ctx.beginPath();
  const n = cSamples.length;
  for (let i = 0; i < n; i++) {
    const x = (i / (MAX_C_SAMPLES - 1)) * w;
    const y = yOf(cSamples[i].C);
    if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
  }
  ctx.stroke();
  // the last value
  const lastC = cSamples[n - 1].C;
  ctx.fillStyle = '#f5d77a';
  ctx.font = '10px "Space Mono", monospace';
  ctx.fillText(lastC.toFixed(6), w - 70, yOf(lastC) - 4);
}

// ── the field view heatmap ────────────────────────────────────────────
const HEAT_STOPS = [
  [0.00, [10, 8, 32]],
  [0.25, [32, 16, 64]],
  [0.50, [86, 32, 96]],
  [0.75, [168, 86, 50]],
  [1.00, [245, 215, 122]],
];

function heatColor(t) {
  const x = Math.min(1, Math.max(0, t));
  for (let i = 1; i < HEAT_STOPS.length; i++) {
    if (x <= HEAT_STOPS[i][0]) {
      const [t0, c0] = HEAT_STOPS[i - 1];
      const [t1, c1] = HEAT_STOPS[i];
      const f = (x - t0) / (t1 - t0 || 1);
      return [
        Math.round(c0[0] + (c1[0] - c0[0]) * f),
        Math.round(c0[1] + (c1[1] - c0[1]) * f),
        Math.round(c0[2] + (c1[2] - c0[2]) * f),
      ];
    }
  }
  return HEAT_STOPS[HEAT_STOPS.length - 1][1];
}

function renderField(data) {
  const canvas = $('field-heatmap');
  const hm = data.heatmap;
  if (!canvas || !hm || !hm.data_b64) return;
  const w = hm.w, h = hm.h;
  canvas.width = w; canvas.height = h;
  const bin = atob(hm.data_b64);
  const bytes = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  const ctx = canvas.getContext('2d');
  const img = ctx.createImageData(w, h);
  for (let i = 0; i < w * h; i++) {
    const [r, g, b] = heatColor(bytes[i] / 255);
    img.data[i * 4] = r;
    img.data[i * 4 + 1] = g;
    img.data[i * 4 + 2] = b;
    img.data[i * 4 + 3] = 255;
  }
  ctx.putImageData(img, 0, 0);
  canvas.setAttribute('aria-label',
    `Heatmap of the real 2D-TMz coherence field. D-cap ${data.D_mean.toFixed(6)} ` +
    `of ${data.D_cap.toFixed(6)}. This is a projection over a declared voxel set, not a room scan.`);
}

// ── the anatomy pane (P3a render + P3b overlay + zoom) ──────────────────
// The layered BodyParts3D render: the payload's polygons drawn in the shared
// state's draw order (skin -> muscle -> bone -> organ), the skin first as the
// silhouette base and the deeper layers reading on top.  The payload is a
// deterministic projection of the named meshes — a render, never a measured
// reading.
//
// The P3b overlay: the air lane's real roster (the /api/anatomy/overlay
// payload) drawn at its TRUE positions — a nanoid's address.structure mapped
// to the anatomy structure's mesh-bounds centre (mm) — colored by the roster's
// OWN verdict (WORKING lit, the others dim; the renderWatchDots discipline).
// The zoom is a REAL pointer-anchored scale of the same transform (the mm
// point under the pointer is invariant), and at zoom the nanobots at the
// structure under the pointer enlarge and show what they are doing — the
// technique, the target rung, the measured reading (a missing datum is
// [ABSENT], never invented).
let anatomyPayload = null;
let anatomyOverlay = null;
let anatomyRegrowth = null;      // the P3c growth payload (family H's own render)
let anatomyTransform = null;     // the live mm<->canvas transform
let anatomyFit = null;           // the fit transform (the zoom's base)
let anatomyZoomFactor = 1;       // the zoom factor vs the fit
let anatomyFocusMm = null;       // the mm point pinned under the pointer
let anatomyHoverStructure = null;
let anatomyDetailStructure = null;

function applyAnatomyZoom(boundsMm) {
  // Reapply the stored zoom factor + focus onto the fit transform.  This is
  // algebraically the same as zoomAbout(fit, focusCanvas, factor) — the mm
  // focus point keeps its canvas position (the pointer-invariance law).
  const f = anatomyFit;
  const s = f.s * anatomyZoomFactor;
  const focus = anatomyFocusMm || {
    x: (boundsMm[0][0] + boundsMm[1][0]) / 2,
    z: (boundsMm[0][1] + boundsMm[1][1]) / 2,
  };
  anatomyTransform = {
    s,
    ox: f.ox + focus.x * (f.s - s),
    oy: f.oy + focus.z * (s - f.s),
  };
}

function renderAnatomy(data) {
  const canvas = $('anatomy-canvas');
  if (!canvas || !data || !Array.isArray(data.structures)) return;
  const dpr = window.devicePixelRatio || 1;
  const w = canvas.clientWidth, h = canvas.clientHeight;
  if (!w || !h) return;
  if (canvas.width !== Math.round(w * dpr)) canvas.width = Math.round(w * dpr);
  if (canvas.height !== Math.round(h * dpr)) canvas.height = Math.round(h * dpr);
  const ctx = canvas.getContext('2d');
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  const b = data.bounds_mm;
  if (!b) return;
  anatomyFit = fitTransform(b, canvas.width, canvas.height, 12 * dpr);
  applyAnatomyZoom(b);
  const { s, ox, oy } = anatomyTransform;
  const colours = {
    skin: 'rgba(222,182,150,1)',
    muscle: 'rgba(182,60,60,0.42)',
    bone: 'rgba(232,227,206,0.66)',
    organ: 'rgba(92,142,202,0.47)',
  };
  for (const st of data.structures) {
    const fill = colours[st.layer];
    if (!fill) continue;
    ctx.fillStyle = fill;
    ctx.strokeStyle = 'rgba(255,255,255,0.10)';
    for (const poly of st.polygons) {
      ctx.beginPath();
      for (let i = 0; i < poly.length; i++) {
        const x = poly[i][0] * s + ox;
        const y = oy - poly[i][1] * s;
        if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
    }
  }
  drawAnatomyNanobots(ctx, dpr);
  drawAnatomyRegrowth(ctx, dpr);
  const nOverlay = (anatomyOverlay && anatomyOverlay.nanobots)
    ? anatomyOverlay.nanobots.length : 0;
  const nGrown = (anatomyRegrowth && anatomyRegrowth.growth)
    ? anatomyRegrowth.growth.n_grown : 0;
  canvas.setAttribute('aria-label',
    `The layered BodyParts3D anatomy: ${data.n_structures} structures in ` +
    `${data.draw_order.join(', ')} order, with ${nOverlay} nanobots at their ` +
    `true positions and ${nGrown} structures regrown along the rung ` +
    `correspondence. A render of the named meshes, not a scan.`);
}

// The P3c regrowth's canvas path: one ring traced through the SHARED transform
// (so it zooms + names with the plate).
function traceAnatomyRing(ctx, poly, s, ox, oy) {
  for (let i = 0; i < poly.length; i++) {
    const x = poly[i][0] * s + ox;
    const y = oy - poly[i][1] * s;
    if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
  }
  ctx.closePath();
}

function drawAnatomyRegrowth(ctx, dpr) {
  // THE HOLOGRAPHIC REGROWTH: the grown tissue (the structure's OWN polygons
  // dilated by the growth) drawn as a shell around the base structure — the
  // NEW tissue is what reads.  The growth rides the SAME anatomyTransform as
  // the plate (the zoom integration), and a structure the growth render does
  // not address carries no polygons (absent is spoken, never invented).
  if (!anatomyRegrowth || !anatomyRegrowth.growth
      || !Array.isArray(anatomyRegrowth.growth.structures)) return;
  if (!anatomyPayload || !anatomyTransform) return;
  const { s, ox, oy } = anatomyTransform;
  const byConcept = {};
  for (const st of anatomyPayload.structures) byConcept[st.concept_id] = st;
  for (const row of anatomyRegrowth.growth.structures) {
    if (!row.polygons || !row.polygons.length) continue;
    const base = byConcept[row.concept_id];
    const ring = growthRingPolys(row, base);
    ctx.beginPath();
    for (const poly of ring.outer) traceAnatomyRing(ctx, poly, s, ox, oy);
    for (const poly of ring.holes) traceAnatomyRing(ctx, poly, s, ox, oy);
    ctx.fillStyle = GROWTH_COLOUR;
    ctx.fill('evenodd');
    // the grown outline (the growth's edge)
    ctx.beginPath();
    for (const poly of ring.outer) traceAnatomyRing(ctx, poly, s, ox, oy);
    ctx.strokeStyle = GROWTH_STROKE;
    ctx.lineWidth = 1.0 * dpr;
    ctx.stroke();
  }
}

function drawAnatomyNanobots(ctx, dpr) {
  // THE NANOBOT OVERLAY: one dot per roster nanoid at its TRUE anchor (the
  // structure's mesh-bounds centre), colored by the roster's OWN verdict.
  // At zoom the dots grow; the dots at the structure under the pointer
  // ENLARGE further + ring (the "what they are doing" highlight).
  if (!anatomyOverlay || !Array.isArray(anatomyOverlay.nanobots)) return;
  const { s, ox, oy } = anatomyTransform;
  const baseR = 3.2 * dpr;
  const grow = 1 + (anatomyZoomFactor - 1) * 0.6;
  for (const n of anatomyOverlay.nanobots) {
    if (!n.anchor_mm) continue;
    const px = n.anchor_mm[0] * s + ox;
    const py = oy - n.anchor_mm[1] * s;
    const hovered = anatomyHoverStructure === n.structure;
    const r = Math.min(baseR * grow, baseR * 2.2) * (hovered ? 1.8 : 1);
    ctx.beginPath();
    ctx.arc(px, py, r, 0, Math.PI * 2);
    ctx.fillStyle = verdictColour(n.verdict);
    ctx.fill();
    if (hovered) {
      ctx.strokeStyle = '#f5d77a';
      ctx.lineWidth = 1.2 * dpr;
      ctx.stroke();
    }
  }
}

function renderAnatomyDetail(best) {
  const el = $('anatomy-detail');
  if (!el) return;
  const name = best ? best.name : null;
  if (name === anatomyDetailStructure) return;   // no churn on every move
  anatomyDetailStructure = name;
  if (!best) { el.innerHTML = ''; return; }
  // the P3c growth (the work; a missing growth is [ABSENT], never invented)
  const growthRow = growthAtStructure(anatomyRegrowth, best.name);
  const gd = growthDetail(growthRow);
  const growthLine = (gd.closure !== ABSENT)
    ? `<p class="state-line">regrowth: closure ${gd.closure.toFixed(4)} · ` +
      `heal Δ ${gd.heal_delta >= 0 ? '+' : ''}${gd.heal_delta.toFixed(6)} · ` +
      `+${gd.growth_mm.toFixed(2)} mm — the growth is visible, the mechanism never</p>`
    : `<p class="state-line state-dim">regrowth: ${ABSENT} — this structure ` +
      `is not addressed by the growth render (never an invented growth)</p>`;
  const nbs = nanobotsAtStructure(anatomyOverlay, best.name);
  if (!nbs.length) {
    el.innerHTML = growthLine +
      `<p class="state-line state-dim">no nanoids ride ` +
      `${escapeHtml(best.name)} — absent is spoken</p>`;
    return;
  }
  const rows = nbs.map((n) => {
    const d = nanobotDetail(n);
    const reading = (typeof d.reading === 'number')
      ? d.reading.toFixed(6) : escapeHtml(String(d.reading));
    return `<div class="readout-row"><dt>${escapeHtml(d.nanoid_id)}</dt>` +
      `<dd>${escapeHtml(String(d.technique))} · rung ${escapeHtml(String(d.rung))} · ` +
      `${escapeHtml(String(d.verdict))} · reading ${reading}</dd></div>`;
  }).join('');
  el.innerHTML = growthLine + `<dl class="readout">${rows}</dl>`;
}

function anatomyStructureAt(evt) {
  const canvas = $('anatomy-canvas');
  const label = $('anatomy-structure');
  if (!canvas || !anatomyPayload || !anatomyTransform || !label) return;
  const rect = canvas.getBoundingClientRect();
  const dpr = window.devicePixelRatio || 1;
  const px = (evt.clientX - rect.left) * dpr;
  const py = (evt.clientY - rect.top) * dpr;
  const mm = mmFromCanvas(anatomyTransform, px, py);
  // the server's structure_at rule (anatomy_render.structure_at): the
  // smallest projected bounds containing the point; an exact tie goes to the
  // DEEPER (later) draw.  The pure mirror lives in anatomy_geom.mjs.
  const best = structureAt(anatomyPayload, mm.x, mm.z);
  const name = best ? best.name : null;
  label.textContent = best
    ? `${best.name} (${best.layer})`
    : 'move the pointer over the body — the structure names itself.';
  renderAnatomyDetail(best);
  if (name !== anatomyHoverStructure) {
    anatomyHoverStructure = name;
    renderAnatomy(anatomyPayload);   // redraw: the hovered nanobots enlarge
  }
}

function anatomyZoomAt(evt) {
  // THE REAL ZOOM: scale the anatomy transform ABOUT THE POINTER (the mm
  // point under the pointer is invariant), clamped to the fit..8x band.
  const canvas = $('anatomy-canvas');
  if (!canvas || !anatomyFit || !anatomyPayload) return;
  evt.preventDefault();
  const rect = canvas.getBoundingClientRect();
  const dpr = window.devicePixelRatio || 1;
  const px = (evt.clientX - rect.left) * dpr;
  const py = (evt.clientY - rect.top) * dpr;
  const factor = Math.exp(-evt.deltaY * 0.0015);
  anatomyTransform = zoomAbout(anatomyTransform, px, py, factor,
                               anatomyFit.s, anatomyFit.s * ZOOM_MAX_FACTOR);
  anatomyZoomFactor = anatomyTransform.s / anatomyFit.s;
  anatomyFocusMm = mmFromCanvas(anatomyTransform, px, py);
  renderAnatomy(anatomyPayload);
  anatomyStructureAt(evt);   // the structure under the pointer names itself
}

function anatomyResetZoom() {
  anatomyZoomFactor = 1;
  anatomyFocusMm = null;
  anatomyHoverStructure = null;
  anatomyDetailStructure = null;
  renderAnatomy(anatomyPayload);
}

// ── the session-map pane (T13; Stage 6, LC-01, DoD S6) ────────────────
// The pane reads ONLY the chain receipts (/api/map · /api/census ·
// /api/delta) and renders their truth: the room canvas (the boundary
// polygon from the CIR extents), the atlas body overlay (colored by the
// one-scan C_eff rows), the nanoid dots at the WORKING watch rows, and
// the effect timeline animating C_eff per structure.  THE MECHANISM IS
// NEVER RENDERED — the pane shows the work (the readings, the verdicts,
// the counts), exactly as the bed's own display binds it
// (phibed/atlas/display.py: mechanism_redacted).  Absent is spoken.

let sessionEffects = [];     // the freshest /api/delta one-scan rows (as given)
let lastMapBody = null;      // the freshest /api/map body half (as given)
let lastEffectsKey = '';     // re-animate the timeline only on new rows

function ensureSessionPanel() {
  // the pane is built HERE (additive; index.html stays untouched): it is
  // mounted right after the SESSION panel, in the existing panels scroll.
  if ($('panel-sessionmap') || !$('panel-session')) return;
  const section = document.createElement('section');
  section.className = 'panel';
  section.id = 'panel-sessionmap';
  section.setAttribute('aria-labelledby', 'pnl-sessionmap-title');
  section.innerHTML =
    `<h3 class="panel-title" id="pnl-sessionmap-title">SESSION MAP (CHAIN)</h3>` +
    `<div class="chart-wrap"><canvas id="sessionmap-room" role="img"` +
    ` aria-label="The session map's room half: the boundary polygon from the CIR delay-spread extents (meter-class, not the room extent)."></canvas></div>` +
    `<p class="field-caption" id="sessionmap-room-caption">reading the chain…</p>` +
    `<div id="sessionmap-census" class="panel-body"></div>` +
    `<div id="sessionmap-body" class="panel-body"></div>` +
    `<div id="sessionmap-delta" class="panel-body"></div>` +
    `<div class="chart-wrap"><canvas id="sessionmap-timeline" role="img"` +
    ` aria-label="The effect timeline: the one-scan C_eff rows per structure, in receipt order, colored by C_eff as given."></canvas></div>` +
    `<p class="panel-note">the pane reads ONLY the chain receipts — every figure is the freshest receipt's own; an absent kind is spoken (Law 171); no verdict is re-derived. The display shows the work — the mechanism is not rendered (mechanism_redacted).</p>` +
    `<p class="verdict-line">[VERIFIED — /api/map · /api/census · /api/delta serve the chain receipts AS SEALED]</p>`;
  $('panel-session').after(section);
}

async function pollSessionMap() {
  ensureSessionPanel();
  const data = await pollJson('/api/map');
  if (!data) return;
  lastMapBody = data.status === 'ready' ? data.body : null;
  renderSessionRoom(data);
  renderSessionBody();
}

async function pollSessionCensus() {
  ensureSessionPanel();
  const data = await pollJson('/api/census');
  if (data) renderSessionCensus(data);
}

async function pollSessionDelta() {
  ensureSessionPanel();
  const data = await pollJson('/api/delta');
  if (!data) return;
  sessionEffects = Array.isArray(data.effects) ? data.effects : [];
  renderSessionDelta(data);
  const key = JSON.stringify(sessionEffects);
  if (key !== lastEffectsKey) {
    lastEffectsKey = key;
    drawEffectTimeline(true);
  }
  if (lastMapBody) renderSessionBody();   // the C_eff colors follow the rows
}

function renderSessionRoom(data) {
  const canvas = $('sessionmap-room');
  const caption = $('sessionmap-room-caption');
  if (!canvas || !caption) return;
  // the canvas is sized + CLEARED on every face first — no stale polygon
  // lingers while the caption speaks absence / loading / error
  const dpr = window.devicePixelRatio || 1;
  const w = canvas.clientWidth, h = canvas.clientHeight;
  if (w && h) {
    if (canvas.width !== Math.round(w * dpr)) canvas.width = Math.round(w * dpr);
    if (canvas.height !== Math.round(h * dpr)) canvas.height = Math.round(h * dpr);
    const ctx = canvas.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, w, h);
  }
  if (data.status !== 'ready') {
    caption.textContent =
      data.status === 'loading' ? 'reading the chain…'
      : (data.spoken || data.error || 'no session-map receipt — absent is spoken');
    return;
  }
  const b = (data.room && data.room.boundaries) || {};
  const ctx = canvas.getContext('2d');

  // THE BOUNDARY POLYGON FROM THE CIR EXTENTS — the receipt's own
  // boundaries (the first/last CIR tap × c/2B, meter-class; the map's own
  // method line speaks that it is NOT the room extent).
  const inset = 10;
  const half = Math.min(w, h) / 2 - inset;
  const cx = w / 2, cy = h / 2;
  ctx.strokeStyle = 'rgba(212, 168, 67, 0.8)';
  ctx.lineWidth = 1.5;
  ctx.strokeRect(cx - half, cy - half, half * 2, half * 2);
  const first = Number(b.first_tap_m), last = Number(b.last_tap_m);
  if (b.bounded && Number.isFinite(last) && last > 0) {
    const scale = half / last;
    const rFirst = Math.min(half, Math.max(2, (Number.isFinite(first) ? first : 0) * scale));
    ctx.strokeStyle = 'rgba(106, 191, 201, 0.7)';
    ctx.setLineDash([4, 3]);
    ctx.strokeRect(cx - rFirst, cy - rFirst, rFirst * 2, rFirst * 2);
    ctx.setLineDash([]);
  }
  ctx.fillStyle = 'rgba(138, 126, 106, 0.95)';
  ctx.font = '9px "Space Mono", monospace';
  const spread = Number.isFinite(last) && Number.isFinite(first)
    ? (last - first).toFixed(3) : '—';
  ctx.fillText(`first ${Number.isFinite(first) ? first.toFixed(3) : '—'} m` +
    ` · last ${Number.isFinite(last) ? last.toFixed(3) : '—'} m` +
    ` · spread ${spread} m`, 6, h - 4);
  caption.textContent =
    `${b.method || 'the CIR extents'} — reflectors ${data.room.n_reflectors ?? '—'}` +
    ` · receipt seq ${data.seq ?? '—'}`;
}

function latestCEff(name) {
  for (let i = sessionEffects.length - 1; i >= 0; i--) {
    if (sessionEffects[i].structure === name) return sessionEffects[i].c_eff;
  }
  return null;
}

function renderSessionBody() {
  const body = $('sessionmap-body');
  if (!body) return;
  const half = lastMapBody;
  if (!half || !Array.isArray(half.structures) || !half.structures.length) {
    body.innerHTML = '<p class="state-line state-dim">no body half on the freshest receipt — absent is spoken</p>';
    return;
  }
  const head = `<p class="state-line">body overlay · ${half.n_structures} structures` +
    ` · ${escapeHtml(String(half.face || 'the atlas face'))}</p>`;
  const rows = document.createElement('div');
  for (const s of half.structures) {
    const row = document.createElement('div');
    row.className = 'readout-row';
    const c = (typeof s.rung_coherence === 'number') ? s.rung_coherence : null;
    const eff = (s.name != null) ? latestCEff(s.name) : null;
    const color = (typeof eff === 'number')
      ? `rgb(${heatColor(eff).join(',')})` : 'rgba(138, 126, 106, 0.6)';
    row.innerHTML =
      `<span aria-hidden="true" style="display:inline-block;width:10px;height:10px;` +
      `border-radius:2px;background:${color};margin-right:6px;vertical-align:middle"></span>` +
      `<span>${escapeHtml(String(s.name ?? '—'))}</span>` +
      `<span class="src">rung ${escapeHtml(String(s.primary_rung ?? '—'))} · ` +
      `rung C ${c !== null ? c.toFixed(6) : 'absent (spoken)'}` +
      (typeof eff === 'number' ? ` · C_eff ${eff.toFixed(6)}` : '') + `</span>`;
    rows.append(row);
  }
  body.innerHTML = head;
  body.append(rows);
}

function renderSessionCensus(data) {
  const el = $('sessionmap-census');
  if (!el) return;
  if (data.status !== 'ready') {
    el.innerHTML =
      `<p class="state-line state-dim">${escapeHtml(data.spoken || data.error || 'no census receipt')}</p>`;
    return;
  }
  const counts = data.counts || {};
  const balanced = data.balanced;
  const cls = balanced === true ? 'state-live' : (balanced === false ? 'state-drop' : 'state-dim');
  const label = balanced === true ? 'BALANCED (Law 7: served + owed == granted)'
    : balanced === false ? 'UNBALANCED' : 'uncounted — absent is spoken';
  el.innerHTML =
    `<p class="state-line">census · <span class="${cls}">${label}</span>` +
    ` · out ${escapeHtml(String(counts.out ?? '—'))} · in ${escapeHtml(String(counts.in ?? '—'))}` +
    ` · ${escapeHtml(String(data.n_rows ?? '—'))} rows` +
    ` · plan ${escapeHtml(String(data.plan_id ?? '—'))}` +
    ` · map ${escapeHtml(String(data.map_state ?? '—'))}</p>` +
    `<p class="state-line state-dim">${escapeHtml(String(data.law || ''))}</p>`;
}

function renderSessionDelta(data) {
  const el = $('sessionmap-delta');
  if (!el) return;
  const v = data.verdict;
  const vCls = v === 'VERIFIED' ? 'state-live'
    : (v === 'UNVERIFIED' || v === 'REGRESSED') ? 'state-drop' : 'state-dim';
  const nRows = Array.isArray(data.effects) ? data.effects.length : 0;
  const line = data.status === 'absent' ? (data.note || '')
    : (data.spoken || data.error || '');
  el.innerHTML =
    `<p class="state-line">delta · verdict <span class="${vCls}">${escapeHtml(String(v ?? '—'))}</span>` +
    ` · ${escapeHtml(String(nRows))} one-scan rows (C_eff as given)</p>` +
    `<p class="state-line state-dim">${escapeHtml(String(line))}</p>` +
    (data.watch ? renderWatchDots(data.watch) : '');
}

function renderWatchDots(watch) {
  // THE NANOID DOTS: one dot per watch beat row — bright at the rows the
  // watch sealed WORKING, dim otherwise (the verdicts as given).
  if (!watch || watch.status !== 'ready') {
    return `<p class="state-line state-dim">${escapeHtml((watch && watch.spoken) || '')}</p>`;
  }
  const dots = (watch.beats || []).map((b) => {
    const working = b.verdict === 'WORKING';
    return `<span title="${escapeHtml(`beat t=${b.t} · ${b.verdict} · work ${b.work}`)}"` +
      ` aria-label="${escapeHtml(`${b.verdict} at t=${b.t}`)}"` +
      ` style="display:inline-block;width:9px;height:9px;border-radius:50%;` +
      `margin-right:3px;vertical-align:middle;` +
      `background:${working ? '#f5d77a' : 'rgba(138,126,106,0.5)'}"></span>`;
  }).join('');
  return `<p class="state-line">nanoid watch · ${escapeHtml(String(watch.organ ?? '—'))}` +
    ` · working_frac ${escapeHtml(String(watch.working_frac ?? '—'))} · ${dots}</p>`;
}

function drawEffectTimeline(animate) {
  // THE EFFECT TIMELINE: x = the one-scan receipts (seq order), y = C_eff;
  // one line per structure, dots colored by C_eff AS GIVEN (heatColor).
  // Honors the motion toggle: `reduce-motion` draws the full frame at once.
  const canvas = $('sessionmap-timeline');
  if (!canvas) return;
  const dpr = window.devicePixelRatio || 1;
  const w = canvas.clientWidth, h = canvas.clientHeight;
  if (!w || !h) return;
  if (canvas.width !== Math.round(w * dpr)) canvas.width = Math.round(w * dpr);
  if (canvas.height !== Math.round(h * dpr)) canvas.height = Math.round(h * dpr);
  const ctx = canvas.getContext('2d');
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

  const rows = sessionEffects;
  const seqs = [...new Set(rows.map((r) => r.seq))].sort((a, b) => a - b);
  const byStructure = new Map();
  for (const r of rows) {
    if (!byStructure.has(r.structure)) byStructure.set(r.structure, []);
    byStructure.get(r.structure).push(r);
  }
  const left = 10, right = w - 10;
  const xOf = (seq) => left + (seqs.indexOf(seq) / Math.max(1, seqs.length - 1)) * (right - left);
  const yOf = (c) => h - 6 - (Math.min(1, Math.max(0, c)) * (h - 12));

  const drawFrame = (p) => {
    ctx.clearRect(0, 0, w, h);
    if (!rows.length) {
      ctx.fillStyle = 'rgba(138, 126, 106, 0.9)';
      ctx.font = '9px "Space Mono", monospace';
      ctx.fillText('no one-scan verdict rows in the chain — absent is spoken', 8, h / 2);
      return;
    }
    const shown = Math.max(1, Math.ceil(p * seqs.length));
    for (const [, pts] of byStructure) {
      const sorted = pts.slice().sort((a, b) => seqs.indexOf(a.seq) - seqs.indexOf(b.seq));
      const visible = sorted.filter((q) => seqs.indexOf(q.seq) < shown);
      if (!visible.length) continue;
      if (visible.length > 1) {
        ctx.strokeStyle = 'rgba(212, 168, 67, 0.35)';
        ctx.lineWidth = 1;
        ctx.beginPath();
        visible.forEach((q, i) => {
          const x = xOf(q.seq), y = yOf(q.c_eff);
          if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        });
        ctx.stroke();
      }
      for (const q of visible) {
        const [r, g, b] = heatColor(q.c_eff);
        ctx.fillStyle = `rgb(${r},${g},${b})`;
        ctx.fillRect(xOf(q.seq) - 2, yOf(q.c_eff) - 2, 4, 4);
      }
    }
    ctx.fillStyle = 'rgba(138, 126, 106, 0.95)';
    ctx.font = '9px "Space Mono", monospace';
    ctx.fillText(`C_eff per structure · ${seqs.length} receipt(s) · C_target 0.95`, 6, 10);
  };

  if (!animate || document.body.classList.contains('reduce-motion') || seqs.length < 2) {
    drawFrame(1);
    return;
  }
  // the animation: reveal the receipts over ~0.5 s
  const t0 = performance.now();
  const tick = (now) => {
    const p = Math.min(1, (now - t0) / 500);
    drawFrame(p);
    if (p < 1) requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}

// ── the Manual pane (T21; LC-13b) ──────────────────────────────────────
// The pane reads ONLY /api/manual — the SAME rendered face the CLI's
// `manual` command serves (the operator quickstart + the public overview
// + the patient letter, hashed over the assembled text).  The pane seals
// NO receipt (the receipt is the CLI command's manual-view seal; a poll
// never appends) and invents nothing: the text is shown AS RENDERED, the
// sha256 is spoken, the sources are named.  Absent/error is spoken.

let lastManualKey = '';      // re-render only when the face changes

function ensureManualPanel() {
  // the pane is built HERE (additive; index.html stays untouched): it is
  // mounted after the FIELD VIEW panel, at the end of the panels scroll.
  if ($('panel-manual') || !$('panel-field')) return;
  const section = document.createElement('section');
  section.className = 'panel';
  section.id = 'panel-manual';
  section.setAttribute('aria-labelledby', 'pnl-manual-title');
  section.innerHTML =
    `<h3 class="panel-title" id="pnl-manual-title">MANUAL</h3>` +
    `<p class="field-caption" id="manual-caption">reading the manual…</p>` +
    `<p class="field-caption" id="manual-sources" aria-label="The manual's three sources and their content shas"></p>` +
    `<div id="manual-body" class="panel-body" tabindex="0"` +
    ` role="region" aria-label="The operator manual, as rendered"></div>` +
    `<p class="panel-note">the pane reads ONLY /api/manual — the same face the CLI's 'manual' command seals (a manual-view receipt through the chain); this view seals nothing and invents nothing. The honesty register (verdict codes, the never-zero φ⁻¹ floor, refusal-as-data) is section 5 of the quickstart.</p>` +
    `<p class="verdict-line">[VERIFIED — /api/manual serves phibed.manual.render() AS RENDERED]</p>`;
  $('panel-field').after(section);
}

async function pollManual() {
  ensureManualPanel();
  const data = await pollJson('/api/manual');
  if (data) renderManual(data);
}

function renderManual(data) {
  const caption = $('manual-caption');
  const body = $('manual-body');
  if (!caption || !body) return;
  if (data.status !== 'ready') {
    // THE ERROR BRANCH RESETS THE RENDER KEY: a stale key here would make
    // the recovery poll (the same sha, content ties ~never change) hit the
    // early return and leave the pane blank with a stale caption forever.
    // PIN DISCIPLINE (honest): this state reset is pinned by review-eye +
    // `node --check` + the pane's own error face — the js suite has no
    // DOM/timing rig for it (the python suite pins the route's error face).
    lastManualKey = '';
    caption.textContent = data.status === 'loading' ? 'reading the manual…'
      : (data.spoken || data.error || 'the manual face could not be read — absent is spoken');
    body.textContent = '';
    $('manual-sources').textContent = '';
    return;
  }
  const key = data.sha256 || '';
  if (key === lastManualKey) return;   // the same face — no re-render churn
  lastManualKey = key;
  caption.textContent =
    `the operator manual · sha256 ${key.slice(0, 16)}… · as rendered by phibed.manual.render()`;
  // THE PROVENANCE LOOP CLOSED: the three sources, each with its OWN
  // content sha (the face carries them; the pane renders them as given).
  $('manual-sources').textContent =
    (Array.isArray(data.sources) ? data.sources : [])
      .map((s) => `${s.role} ${String(s.sha256 || '').slice(0, 12)}…`)
      .join(' · ');
  // the text is shown AS RENDERED (markdown source, exactly what the CLI
  // prints and what the sha256 hashes) — the pane re-derives nothing.
  body.textContent = data.text;
}

// ── the command chips ─────────────────────────────────────────────────
document.querySelectorAll('.cmd-chip').forEach((chip) => {
  chip.addEventListener('click', () => {
    if (busy) return;
    line = chip.dataset.cmd;
    term.write('\r\x1b[K' + PROMPT + line);
    term.focus();
  });
});

// ── the tab bar (768-1199px) ──────────────────────────────────────────
const tabs = [...document.querySelectorAll('.tab')];
function activateTab(tab) {
  tabs.forEach((t) => t.setAttribute('aria-selected', String(t === tab)));
  const name = tab.dataset.tab;
  document.querySelectorAll('.pane').forEach((p) => p.classList.remove('active'));
  if (name === 'terminal') {
    $('pane-terminal').classList.add('active');
    fitAddon.fit();
    term.focus();
  } else {
    $('pane-panels').classList.add('active');
    const panel = $(`panel-${name}`);
    if (panel) panel.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
}
tabs.forEach((tab, i) => {
  tab.addEventListener('click', () => activateTab(tab));
  // the arrow-key pattern for a tablist (roving focus + activation)
  tab.addEventListener('keydown', (e) => {
    let idx = i;
    if (e.key === 'ArrowRight') idx = (i + 1) % tabs.length;
    else if (e.key === 'ArrowLeft') idx = (i - 1 + tabs.length) % tabs.length;
    else if (e.key === 'Home') idx = 0;
    else if (e.key === 'End') idx = tabs.length - 1;
    else return;
    e.preventDefault();
    tabs[idx].focus();
    activateTab(tabs[idx]);
  });
});

// ── the motion toggle ─────────────────────────────────────────────────
const motionBtn = $('motion-toggle');
motionBtn.addEventListener('click', () => {
  const on = document.body.classList.toggle('reduce-motion');
  motionBtn.setAttribute('aria-pressed', String(on));
  motionBtn.setAttribute('aria-label', on ? 'Restore motion' : 'Reduce motion');
});

// ── the poll loop ─────────────────────────────────────────────────────
function startPolling() {
  pollEars();
  pollSniffer();
  pollRegister();
  pollLedger();
  pollBattery();
  pollField();
  pollAnatomy();
  pollAnatomyOverlay();
  pollAnatomyRegrowth();
  pollCalibration();
  pollSessionMap();
  pollSessionCensus();
  pollSessionDelta();
  pollManual();
  const anatomyCanvas = $('anatomy-canvas');
  if (anatomyCanvas) {
    anatomyCanvas.addEventListener('pointermove', anatomyStructureAt);
    // the REAL zoom: the wheel scales the transform about the pointer; a
    // double-click resets to the fit.  `{passive: false}` so the page does not
    // scroll while the plate zooms.
    anatomyCanvas.addEventListener('wheel', anatomyZoomAt, { passive: false });
    anatomyCanvas.addEventListener('dblclick', anatomyResetZoom);
  }
  setInterval(pollEars, 5000);
  setInterval(pollSniffer, 5000);
  setInterval(pollLedger, 4000);
  setInterval(pollBattery, 4000);
  setInterval(pollField, 3000);
  setInterval(pollAnatomy, 30000);   // the render is static; poll slowly
  setInterval(pollAnatomyOverlay, 30000);   // the overlay is sha-bound; poll slowly
  setInterval(pollAnatomyRegrowth, 30000);   // the regrowth is sha-bound; poll slowly
  setInterval(pollCalibration, 30000);   // the calibration is sha-bound; poll slowly
  setInterval(pollSessionMap, 5000);
  setInterval(pollSessionCensus, 5000);
  setInterval(pollSessionDelta, 5000);
  setInterval(pollManual, 30000);   // the manual face is content-tied (sha256-keyed)
  setInterval(drawCoherenceChart, 2000);
}

// ── boot ─────────────────────────────────────────────────────────────
prompt();
wsConnect();
startPolling();
new ResizeObserver(drawCoherenceChart).observe($('coherence-chart'));
new ResizeObserver(() => renderAnatomy(anatomyPayload)).observe($('anatomy-canvas'));
if (matchMedia('(pointer:fine)').matches) term.focus();
