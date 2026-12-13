#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""THE ROOM MODEL GENERATOR — runs the sensor suite (seed 1900) and writes
ROOM_MODEL.html: the room as the FIELD SENSORS understand it.

THE MODEL IS NOT A BOX WITH BLOCKS. It is the sensors' own picture:
  1. THE NODE FIELD — the 1200 cells as phi-addressed nodes (0033/0027/3d-001):
     the golden-angle rung -> the colour, the sqrt-radial rank -> the size, the
     phi-ladder rung -> the brightness; the free/occupied features.
  2. THE MODE SPECTRUM — the 63 cavity modes (724) on the room's own
     dimensions, the fundamentals f100/f010/f001, and the DIMENSIONAL READOUT
     (Lx/Ly/Lz read back from the frequencies: the frequency -> the geometry).
  3. THE QUASI-NEURON LOCATION — the bot's position marker with its node
     address (the golden index, the ladder rung, the coherence) and its feature.
  4. THE GEOMETRY — the free volume, the medial disc (r = 0.9698 m = the
     medial axis's maximal ridge), the medial axis, the obstacles
     (wall/desk/bench), and the build origin (the mapped free volume's
     centroid) with its clearance disc.
  5. THE SENSOR OVERLAYS — the 576 golden-angle beam rungs (954), the anchors,
     the drive paths, and the first-order multi-path term (862/863 + 840 + 189).
  6. THE LAYERS + THE UI — the toggles, the legend, the info panel (the
     accuracy, the node count, the mode fundamentals, the dimensional readout,
     the location's address/coherence, the recipe, the zero-discipline line),
     the orbit/zoom/pan, and a SELF-VERIFYING FOOTER (the model's data digest
     recomputed in JavaScript vs the sensor run's digest).

THE PHYSICS: the corpus's only. The data is ``nanobot_sensors.model_data`` —
one coordinated body (3d-036), computed once and cached, digested with the
fixed-precision canonical form (the Python and the JavaScript digests match
byte-for-byte). A missing/empty map is refused honestly (ABSENT, never a bare
zero).

VERIFY: ``python tools/sc_room.py`` recomputes the sensor run and compares every
layer's data (ROOM_MODEL_MATCH True). The HTML's footer recomputes the digest
in the browser.
"""
from __future__ import annotations

import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "core"))
from nanobot_paths import NB_ROOT, PHYLLO_DIR, XRF_DIR, register_paths  # noqa: E402

register_paths()

import nanobot_sensors as S
import nanobot_plugin as NB

SOUL_SEED = 1900


def _recipe_block() -> dict:
    """The recipe block (the phyllo's own recipe_book; ABSENT if unreachable).

    THE WHY: the recipe is carried OUTSIDE the digested core (it is not the
    sensor run); the phyllo's book is the corpus's own machinery. If the book
    is unreachable the block is ABSENT - spoken, never substituted.
    """
    try:
        import recipe_book as rbk
        r = rbk.preflight(rbk.RECIPES[0])
        cycles = int(math.ceil(r.get("cycles") or 100))
        from corpus_transport import corpus_concentration
        cc = corpus_concentration(cycles, r.get("required_C") or 2.349)
        return {"id": r["id"], "product": r.get("product"),
                "cycles": cycles, "hours": r.get("hours"),
                "required_C": r.get("required_C"),
                "C_corpus": cc["C_corpus"], "meets": bool(cc["meets"]),
                "source": "the phyllo's recipe_book.RECIPES[0] (computed)"}
    except Exception as exc:  # the phyllo is ABSENT -> spoken, never invented
        return {"id": "ABSENT", "reason": f"the phyllo's recipe book is ABSENT: {exc}",
                "source": "ABSENT (spoken, never substituted)"}


def build_model() -> dict:
    """Run the sensor suite (seed 1900) and return the HTML's data block."""
    recipe = _recipe_block()
    mdl = S.model_data(seed=SOUL_SEED, recipe=recipe, use_cache=True)
    return mdl


TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>THE ROOM MODEL — the field sensors</title>
<style>
  :root { --gold:#ffd700; --cyan:#7fd4ff; --ok:#7fe28f; --dim:#8a94a0; }
  * { box-sizing:border-box; }
  body { margin:0; background:#0b0d10; color:#d8dce2;
         font-family:Consolas,"Cascadia Mono",monospace; overflow:hidden; }
  canvas { display:block; }
  .box { position:fixed; background:rgba(10,12,16,.90); border:1px solid #2a3138;
         border-radius:6px; padding:10px 12px; font-size:12px; line-height:1.5; }
  #panel { top:12px; left:12px; max-width:360px; }
  #panel h1 { font-size:14px; color:var(--gold); margin:0 0 2px; letter-spacing:.5px; }
  #panel .sub { color:var(--dim); font-size:11px; margin-bottom:8px; }
  #panel .row { display:flex; justify-content:space-between; gap:10px; }
  #panel .row span { color:#9aa7b4; }
  #panel .row b { color:#e8edf2; font-weight:600; }
  #panel .ok { color:var(--ok); }
  #panel .gold { color:var(--gold); }
  #panel .cy { color:var(--cyan); }
  #panel hr { border:0; border-top:1px solid #232a31; margin:7px 0; }
  #panel .note { color:#6f7b88; font-size:11px; }
  #modes { top:12px; right:12px; width:430px; }
  #modes h2 { font-size:12px; color:var(--gold); margin:0 0 6px; }
  #modes canvas { width:100%; height:150px; background:#0e1116;
                  border:1px solid #232a31; border-radius:4px; }
  #modes .ro { margin-top:6px; font-size:11px; color:#9aa7b4; }
  #modes .ro b { color:#e8edf2; }
  #layers { bottom:12px; left:12px; columns:2; column-gap:16px; }
  #layers label { display:block; margin:3px 0; cursor:pointer; white-space:nowrap; }
  #layers input { accent-color:var(--gold); }
  #legend { bottom:12px; right:12px; max-width:300px; font-size:11px; }
  #legend h2 { font-size:12px; color:var(--gold); margin:0 0 5px; }
  #legend .sw { display:inline-block; width:10px; height:10px; border-radius:50%;
               margin-right:5px; vertical-align:middle; }
  #legend .ramp { height:9px; border-radius:4px; margin:4px 0 2px;
                  background:linear-gradient(90deg,#f44336,#ffeb3b,#4caf50,#2196f3,#9c27b0,#f44336); }
  #footer { bottom:12px; left:50%; transform:translateX(-50%);
            font-size:11px; color:#9aa7b4; max-width:520px; text-align:center; }
  #footer code { color:var(--cyan); font-size:10px; }
  #footer .ok { color:var(--ok); }
  #footer .bad { color:#ff6b6b; }
  #hint { position:fixed; top:12px; left:50%; transform:translateX(-50%);
          color:#5a6572; font-size:11px; }
  #fallback { position:fixed; inset:0; display:none; background:#0b0d10; }
  #fallback canvas { width:100%; height:100%; }
  #fallback .msg { position:fixed; top:12px; left:12px; color:var(--gold);
                   font-size:13px; background:rgba(10,12,16,.9);
                   padding:8px 10px; border:1px solid #2a3138; border-radius:6px; }
  @media (max-width:1100px) { #modes { display:none !important; } }
</style>
<script type="importmap">
{"imports": {"three": "https://unpkg.com/three@0.160.0/build/three.module.js",
             "three/addons/": "https://unpkg.com/three@0.160.0/examples/jsm/"}}
</script>
</head>
<body>
<div id="panel" class="box"></div>
<div id="modes" class="box"></div>
<div id="layers" class="box"></div>
<div id="legend" class="box"></div>
<div id="footer" class="box"></div>
<div id="hint">the drag: the orbit · the wheel: the zoom · the right-drag: the pan</div>
<div id="fallback"><div class="msg">THE 2D FALLBACK (the Three.js CDN is unreachable) — the room's node field, top-down</div><canvas id="fbc"></canvas></div>

<script type="module">
const DATA = __DATA__;
const CORE = DATA.core, META = DATA.meta, RECIPE = DATA.recipe, DIGEST = DATA.digest;
const ROOM = CORE.room, W = ROOM.w, D = ROOM.d, CELL = ROOM.cell,
      NX = ROOM.nx, NY = ROOM.ny, RH = ROOM.height;
const NF = CORE.node_field, MODES = CORE.mode_spectrum, GEO = CORE.geometry,
      LOC = CORE.location, FORM = CORE.formation, SENS = CORE.sensors,
      ORIGIN = CORE.origin, ANCHORS = CORE.anchors;

// ---------------------------------------------------------------------------
// THE CANONICAL DIGEST (the fixed-precision form; matches nanobot_sensors.py)
// ---------------------------------------------------------------------------
function canon(o) {
  if (Array.isArray(o)) return "[" + o.map(canon).join(",") + "]";
  if (o && typeof o === "object")
    return "{" + Object.keys(o).sort().map(k => JSON.stringify(k) + ":" + canon(o[k])).join(",") + "}";
  if (typeof o === "boolean") return o ? "true" : "false";
  if (o === null) return "null";
  if (typeof o === "number") { let s = o.toFixed(6); if (parseFloat(s) === 0) s = "0.000000"; return s; }
  return JSON.stringify(String(o));
}
function sha256Hex(s) {
  const bytes = new TextEncoder().encode(s);
  const K = [0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,
             0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,
             0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,
             0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
             0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,
             0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
             0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,
             0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];
  let h = [0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19];
  const l = bytes.length, bitLen = l * 8;
  const padded = new Uint8Array(((l + 9 + 63) & ~63));
  padded.set(bytes); padded[l] = 0x80;
  const dv = new DataView(padded.buffer);
  dv.setUint32(padded.length - 4, bitLen >>> 0, false);
  dv.setUint32(padded.length - 8, Math.floor(bitLen / 0x100000000), false);
  const w = new Uint32Array(64);
  for (let i = 0; i < padded.length; i += 64) {
    for (let t = 0; t < 16; t++) w[t] = dv.getUint32(i + t * 4, false);
    for (let t = 16; t < 64; t++) {
      const s0 = (((w[t-15]>>>7)|(w[t-15]<<25)) ^ ((w[t-15]>>>18)|(w[t-15]<<14)) ^ (w[t-15]>>>3)) >>> 0;
      const s1 = (((w[t-2]>>>17)|(w[t-2]<<15)) ^ ((w[t-2]>>>19)|(w[t-2]<<13)) ^ (w[t-2]>>>10)) >>> 0;
      w[t] = (w[t-16] + s0 + w[t-7] + s1) >>> 0;
    }
    let [a,b,c,d,e,f,g,hh] = h;
    for (let t = 0; t < 64; t++) {
      const S1 = (((e>>>6)|(e<<26)) ^ ((e>>>11)|(e<<21)) ^ ((e>>>25)|(e<<7))) >>> 0;
      const ch = ((e & f) ^ (~e & g)) >>> 0;
      const t1 = (hh + S1 + ch + K[t] + w[t]) >>> 0;
      const S0 = (((a>>>2)|(a<<30)) ^ ((a>>>13)|(a<<19)) ^ ((a>>>22)|(a<<10))) >>> 0;
      const maj = ((a & b) ^ (a & c) ^ (b & c)) >>> 0;
      const t2 = (S0 + maj) >>> 0;
      hh = g; g = f; f = e; e = (d + t1) >>> 0; d = c; c = b; b = a; a = (t1 + t2) >>> 0;
    }
    h = [(h[0]+a)>>>0,(h[1]+b)>>>0,(h[2]+c)>>>0,(h[3]+d)>>>0,(h[4]+e)>>>0,(h[5]+f)>>>0,(h[6]+g)>>>0,(h[7]+hh)>>>0];
  }
  return h.map(x => x.toString(16).padStart(8, "0")).join("");
}
const DIG = (() => { const s = canon(CORE); return { s, computed: sha256Hex(s), embedded: DIGEST, ok: sha256Hex(s) === DIGEST }; })();

// ---------------------------------------------------------------------------
// THE INFO PANEL + THE LAYERS + THE LEGEND + THE FOOTER
// ---------------------------------------------------------------------------
const el = id => document.getElementById(id);
const fmt = (x, n=4) => Number(x).toFixed(n);
const FEATURE_COLORS = { free:"#7fe28f", wall:"#8a94a0", desk:"#c98a4a", bench:"#b06a3a" };

function populatePanel() {
  const f = MODES.fundamentals, ro = MODES.dimensional_readout;
  const q = LOC.quasi_neuron, lm = LOC.layout_meaning;
  const rec = RECIPE || {};
  const featRows = Object.entries(NF.features).map(([k,v]) =>
    `<div class="row"><span>the ${k}</span><b>${Number(v).toFixed(0)} nodes</b></div>`).join("");
  el("panel").innerHTML = `
    <h1>THE ROOM MODEL</h1>
    <div class="sub">the field sensors' picture of the room</div>
    <div class="row"><span>the map accuracy</span><b class="ok">${fmt(CORE.accuracy_pct,1)}%</b></div>
    <div class="row"><span>the beams (the golden rungs)</span><b>${Number(CORE.beams).toFixed(0)}</b></div>
    <div class="row"><span>the node field</span><b class="cy">${Number(NF.n_nodes).toFixed(0)} nodes</b></div>
    ${featRows}
    <hr>
    <div class="row"><span>the mode spectrum</span><b>${Number(MODES.n_modes).toFixed(0)} modes</b></div>
    <div class="row"><span>f100 / f010 / f001</span><b class="gold">${fmt(f.f100_hz/1e6,4)} / ${fmt(f.f010_hz/1e6,4)} / ${fmt(f.f001_hz/1e6,4)} MHz</b></div>
    <div class="row"><span>the dimensional readout</span><b>${fmt(ro.Lx_m,3)} / ${fmt(ro.Ly_m,3)} / ${fmt(ro.Lz_m,3)} m</b></div>
    <div class="row"><span>the aspect vs phi</span><b>${fmt(ro.aspect_read,4)} (${fmt(ro.aspect_phi_deviation*100,2)}%)</b></div>
    <hr>
    <div class="row"><span>the quasi-neuron</span><b class="cy">golden ${Number(q.golden_index).toFixed(0)} · rung ${fmt(q.ladder_rung,3)}</b></div>
    <div class="row"><span>the coherence C_phi(kappa)</span><b class="ok">${fmt(q.coherence,6)}</b></div>
    <div class="row"><span>the node's room feature</span><b>${lm.feature} (the nearest ${lm.nearest_feature})</b></div>
    <div class="row"><span>the fix</span><b>(${fmt(LOC.fix_xy_m[0],4)}, ${fmt(LOC.fix_xy_m[1],4)}) m</b></div>
    <hr>
    <div class="row"><span>the recipe</span><b class="gold">${rec.id || "ABSENT"}</b></div>
    <div class="row"><span>C_corpus / required</span><b>${rec.C_corpus != null ? fmt(rec.C_corpus,4) : "ABSENT"} / ${rec.required_C != null ? fmt(rec.required_C,3) : "ABSENT"}</b></div>
    <div class="note" style="margin-top:6px">${META.zero_discipline}</div>
    <div class="note" style="margin-top:4px">the laws: ${META.law}</div>`;
}

const LAYER_DEFS = [
  ["lyrNode",  "the node field (the 1200 nodes)"],
  ["lyrModes", "the mode spectrum (the overlay)"],
  ["lyrLoc",   "the quasi-neuron location"],
  ["lyrGeom",  "the geometry (the free volume, the disc, the obstacles)"],
  ["lyrBeams", "the beams (the 576 golden rungs)"],
  ["lyrAnch",  "the anchors (the CSI ear)"],
  ["lyrForm",  "the formation (the slots + the coupling)"],
  ["lyrVol",   "the build volume (the origin + the clearance)"],
  ["lyrDrive", "the drive paths"],
  ["lyrMp",    "the multi-path term"],
];
function populateLayers() {
  el("layers").innerHTML = "<b style='color:var(--gold)'>THE LAYERS</b>" +
    LAYER_DEFS.map(([id, t]) => `<label><input type="checkbox" id="${id}" checked> ${t}</label>`).join("");
}
function populateLegend() {
  el("legend").innerHTML = `
    <h2>THE LEGEND</h2>
    <div><span class="sw" style="background:linear-gradient(90deg,#f44336,#ffeb3b,#4caf50,#2196f3,#9c27b0)"></span> the colour = the golden-angle rung k (0..143)</div>
    <div style="margin-top:4px">the size = the sqrt-radial rank &nbsp;·&nbsp; the brightness = the phi-ladder rung</div>
    <div class="ramp"></div>
    <div style="display:flex;justify-content:space-between"><span>rung 0</span><span>rung 143</span></div>
    <div style="margin-top:6px">${Object.entries(FEATURE_COLORS).map(([k,v]) =>
      `<span class="sw" style="background:${v}"></span> ${k}&nbsp;&nbsp;`).join("")}</div>
    <div style="margin-top:6px;color:#6f7b88">the occupied nodes are dimmed; the free nodes carry the full phi-address.</div>`;
}
function populateFooter() {
  const ok = DIG.ok;
  el("footer").innerHTML =
    `the model's data digest (recomputed in this page) <code>${DIG.computed.slice(0,20)}...</code><br>` +
    `the sensor run's digest <code>${DIG.embedded.slice(0,20)}...</code> ` +
    (ok ? `<span class="ok">[VERIFIED — the model carries the sensor run's data]</span>`
        : `<span class="bad">[MISMATCH — the model's data was altered]</span>`);
}

// ---------------------------------------------------------------------------
// THE MODE SPECTRUM OVERLAY (the 63 modes + the fundamentals + the readout)
// ---------------------------------------------------------------------------
function drawModes() {
  const box = el("modes");
  const modes = MODES.modes;
  const f = MODES.fundamentals;
  const fund = new Set([f.f100_hz, f.f010_hz, f.f001_hz]);
  const ro = MODES.dimensional_readout;
  box.innerHTML = `<h2>THE MODE SPECTRUM — the cavity law 724 · ${modes.length} modes</h2><canvas id="modecv"></canvas>
    <div class="ro">the fundamentals <b class="gold">f100 ${fmt(f.f100_hz/1e6,4)} · f010 ${fmt(f.f010_hz/1e6,4)} · f001 ${fmt(f.f001_hz/1e6,4)} MHz</b><br>
    the dimensional readout (the frequency -> the geometry): <b>Lx ${fmt(ro.Lx_m,4)} · Ly ${fmt(ro.Ly_m,4)} · Lz ${fmt(ro.Lz_m,4)} m</b>
    (the declared ${ROOM.w} / ${ROOM.d} / ${ROOM.height}; the ratios ${fmt(ro.Lx_ratio,6)} / ${fmt(ro.Ly_ratio,6)} / ${fmt(ro.Lz_ratio,6)})<br>
    the phi-motion (724/185): the kappa=1 breath of f100 <b>+${fmt((modes[0].f_phi_k1_hz/modes[0].f_hz-1)*100,2)}%</b></div>`;
  const cv = el("modecv"), dpr = window.devicePixelRatio || 1;
  const cw = cv.clientWidth || 400, ch = cv.clientHeight || 150;
  cv.width = cw * dpr; cv.height = ch * dpr;
  const g = cv.getContext("2d"); g.scale(dpr, dpr);
  g.clearRect(0, 0, cw, ch);
  const fmax = modes[modes.length-1].f_hz, fmin = modes[0].f_hz;
  const pad = 6, bw = (cw - pad*2) / modes.length;
  modes.forEach((m, i) => {
    const h = (ch - 24) * (0.15 + 0.85 * (Math.log(m.f_hz/fmin) / Math.log(fmax/fmin)));
    const x = pad + i * bw;
    if (fund.has(m.f_hz)) g.fillStyle = "#ffd700";
    else if (m.f_phi_k1_hz > m.f_hz) g.fillStyle = "#7fd4ff";
    else g.fillStyle = "#3a5a78";
    g.fillRect(x, ch - 12 - h, Math.max(1, bw-1), h);
  });
  g.fillStyle = "#8a94a0"; g.font = "10px Consolas,monospace";
  g.fillText(`${fmt(fmin/1e6,2)} MHz`, pad, ch - 1);
  const rt = `${fmt(fmax/1e6,2)} MHz`; g.fillText(rt, cw - g.measureText(rt).width - 2, ch - 1);
  g.fillText("the gold: the fundamentals · the blue: the phi-breathing modes", pad, 11);
}

// ---------------------------------------------------------------------------
// THE 3D SCENE
// ---------------------------------------------------------------------------
let renderer, scene, camera, controls;
const groups = {};

function makeText(txt, color) {
  const c = document.createElement("canvas"); c.width = 512; c.height = 80;
  const g = c.getContext("2d");
  g.font = "30px Consolas,monospace"; g.fillStyle = color || "#d8dce2";
  g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(txt, 256, 40);
  const t = new THREE.CanvasTexture(c); t.anisotropy = 4; return t;
}
function label(txt, color, scale) {
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: makeText(txt, color), transparent: true, depthTest: false }));
  s.scale.set(scale || 1.0, (scale || 1.0) * 0.156, 1); return s;
}
const isFree = (ix, iy) => CORE.truth[ix][iy] <= 0.5;

// the node field: the golden-angle rung -> the colour, the sqrt-radial rank ->
// the size, the phi-ladder rung -> the brightness
function buildNodeField() {
  const g = new THREE.Group();
  const N = NF.nodes.length;
  const rungMin = NF.addresses.rung_min, rungMax = NF.addresses.rung_max;
  const pos = new Float32Array(N*3), col = new Float32Array(N*3),
        size = new Float32Array(N), alpha = new Float32Array(N);
  const c = new THREE.Color();
  NF.nodes.forEach((n, i) => {
    pos[i*3] = n.x; pos[i*3+1] = n.y; pos[i*3+2] = 0.03;
    const bright = (n.ladder_rung - rungMin) / Math.max(1e-9, rungMax - rungMin);
    c.setHSL(((n.golden_index % 144) / 144), 0.85, 0.30 + 0.34 * bright);
    const occ = n.feature !== "free";
    if (occ) { c.lerp(new THREE.Color(0x2a3138), 0.55); }
    col[i*3] = c.r; col[i*3+1] = c.g; col[i*3+2] = c.b;
    size[i] = 0.014 + 0.055 * Math.sqrt((n.radial_rank + 0.5) / N);
    alpha[i] = occ ? 0.42 : 0.95;
  });
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  geo.setAttribute("aColor", new THREE.BufferAttribute(col, 3));
  geo.setAttribute("aSize", new THREE.BufferAttribute(size, 1));
  geo.setAttribute("aAlpha", new THREE.BufferAttribute(alpha, 1));
  const mat = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: `attribute vec3 aColor; attribute float aSize; attribute float aAlpha;
      varying vec3 vC; varying float vA;
      void main(){ vC=aColor; vA=aAlpha; vec4 mv=modelViewMatrix*vec4(position,1.0);
        gl_PointSize = aSize*(420.0/max(0.1,-mv.z)); gl_Position=projectionMatrix*mv; }`,
    fragmentShader: `varying vec3 vC; varying float vA;
      void main(){ vec2 uv=gl_PointCoord-vec2(0.5); float d=length(uv);
        float a=smoothstep(0.5,0.04,d)*vA; if(a<0.01) discard; gl_FragColor=vec4(vC,a); }`
  });
  g.add(new THREE.Points(geo, mat));
  // the field's coherence centre (the weighted free-volume centre)
  const [fcx, fcy] = NF.addresses.coherence_centre_m;
  const ring = new THREE.Mesh(new THREE.RingGeometry(0.05, 0.075, 32),
    new THREE.MeshBasicMaterial({ color: 0x7fe28f, side: THREE.DoubleSide, transparent: true, opacity: 0.8 }));
  ring.rotation.x = -Math.PI/2; ring.position.set(fcx, fcy, 0.04); g.add(ring);
  const cl = label("the coherence centre", "#7fe28f", 0.9); cl.position.set(fcx, fcy, 0.22); g.add(cl);
  return g;
}

// the mode spectrum's 3D twin: the 63 modes as a frequency comb on the back wall
function buildModeBars() {
  const g = new THREE.Group();
  const modes = MODES.modes, fmax = modes[modes.length-1].f_hz;
  const z0 = RH + 0.35, y0 = D + 0.55;
  modes.forEach((m, i) => {
    const h = 0.18 + 1.5 * (m.f_hz / fmax);
    const geo = new THREE.BoxGeometry(0.055, 0.055, h);
    const mat = new THREE.MeshStandardMaterial({
      color: (m.f_hz === MODES.fundamentals.f100_hz || m.f_hz === MODES.fundamentals.f010_hz ||
              m.f_hz === MODES.fundamentals.f001_hz) ? 0xffd700 : 0x2f6f92,
      emissive: 0x0a2a3a, transparent: true, opacity: 0.9 });
    const bar = new THREE.Mesh(geo, mat);
    bar.position.set(0.25 + i * (W - 0.5) / Math.max(1, modes.length - 1), y0, z0 + h / 2);
    g.add(bar);
  });
  const l = label("the mode spectrum (the 63 cavity modes)", "#ffd700", 1.4);
  l.position.set(W/2, y0, z0 + 1.8); g.add(l);
  return g;
}

function buildGeometry() {
  const g = new THREE.Group();
  // the free volume (the declared free cells, exact)
  const freeCells = [];
  for (let ix = 0; ix < NX; ix++) for (let iy = 0; iy < NY; iy++) if (isFree(ix, iy)) freeCells.push([ix, iy]);
  const fg = new THREE.PlaneGeometry(CELL * 0.96, CELL * 0.96);
  const fm = new THREE.MeshBasicMaterial({ color: 0x2f6f4f, transparent: true, opacity: 0.10, side: THREE.DoubleSide });
  const inst = new THREE.InstancedMesh(fg, fm, freeCells.length);
  const m4 = new THREE.Matrix4();
  freeCells.forEach(([ix, iy], i) => {
    m4.makeTranslation((ix + 0.5) * CELL, (iy + 0.5) * CELL, 0.006);
    inst.setMatrixAt(i, m4);
  });
  inst.instanceMatrix.needsUpdate = true; g.add(inst);
  // the medial disc (the largest inscribed disc = the medial axis's maximal ridge)
  const dc = GEO.clearance.disc_cell, dr = GEO.clearance.disc_radius_m;
  const dcx = (dc[0] + 0.5) * CELL, dcy = (dc[1] + 0.5) * CELL;
  const disc = new THREE.Mesh(new THREE.CircleGeometry(dr, 72),
    new THREE.MeshBasicMaterial({ color: 0xffd700, transparent: true, opacity: 0.07, side: THREE.DoubleSide }));
  disc.rotation.x = -Math.PI/2; disc.position.set(dcx, dcy, 0.012); g.add(disc);
  const dring = new THREE.Mesh(new THREE.RingGeometry(dr - 0.012, dr, 96),
    new THREE.MeshBasicMaterial({ color: 0xffd700, transparent: true, opacity: 0.75, side: THREE.DoubleSide }));
  dring.rotation.x = -Math.PI/2; dring.position.set(dcx, dcy, 0.014); g.add(dring);
  const dl = label(`the medial disc r ${fmt(dr,4)} m`, "#ffd700", 1.1);
  dl.position.set(dcx, dcy - dr - 0.16, 0.12); g.add(dl);
  // the medial axis (the EDT's local maxima, the top ridge)
  const med = GEO.clearance.medial_top;
  const pts = med.map(m => new THREE.Vector3((m.cell[0] + 0.5) * CELL, (m.cell[1] + 0.5) * CELL, 0.05));
  if (pts.length > 1) {
    g.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts),
      new THREE.LineBasicMaterial({ color: 0x7fd4ff, transparent: true, opacity: 0.85 })));
  }
  pts.forEach(p => {
    const s = new THREE.Mesh(new THREE.SphereGeometry(0.028),
      new THREE.MeshStandardMaterial({ color: 0x7fd4ff, emissive: 0x1a5a7a }));
    s.position.copy(p); g.add(s);
  });
  const ml = label("the medial axis", "#7fd4ff", 0.9);
  if (pts.length) { ml.position.copy(pts[0]); ml.position.z = 0.28; } g.add(ml);
  // the obstacles (the bounding boxes of the components)
  GEO.obstacles.forEach(o => {
    const [sx, sy] = o.span_m;
    const cx = o.centroid_m[0], cy = o.centroid_m[1];
    const h = o.label === "wall" ? RH : 0.75;
    const edges = new THREE.LineSegments(
      new THREE.EdgesGeometry(new THREE.BoxGeometry(sx, sy, h)),
      new THREE.LineBasicMaterial({ color: FEATURE_COLORS[o.label] || 0xffffff, transparent: true, opacity: 0.9 }));
    edges.position.set(cx, cy, h / 2); g.add(edges);
    const l = label(o.label, FEATURE_COLORS[o.label] || "#ffffff", 0.85);
    l.position.set(cx, cy, h + 0.16); g.add(l);
  });
  return g;
}

function buildAnchors() {
  const g = new THREE.Group();
  ANCHORS.forEach((a, ai) => {
    const s = new THREE.Mesh(new THREE.SphereGeometry(0.075),
      new THREE.MeshStandardMaterial({ color: 0x7fd4ff, emissive: 0x1a5a7a }));
    s.position.set(a.x, a.y, a.z); g.add(s);
    const ring = new THREE.Mesh(new THREE.RingGeometry(0.11, 0.14, 40),
      new THREE.MeshBasicMaterial({ color: 0x7fd4ff, side: THREE.DoubleSide, transparent: true, opacity: 0.6 }));
    ring.position.set(a.x, a.y, a.z); g.add(ring);
    const l = label(a.label, "#7fd4ff", 0.8); l.position.set(a.x, a.y, a.z + 0.16); g.add(l);
  });
  return g;
}

function buildBeams() {
  const g = new THREE.Group();
  const z = 1.15, verts = [], cols = [];
  const c = new THREE.Color();
  SENS.beam_rungs.forEach(r => {
    const a = ANCHORS[r.anchor];
    const th = r.theta_rad, dx = Math.cos(th), dy = Math.sin(th);
    // the ray walk on the declared room (the echolocation's own beam)
    let hit = ROOM_DIAGONAL;
    for (let s = 1; s <= 60; s++) {
      const x = a.x + dx * s * CELL, y = a.y + dy * s * CELL;
      const ix = Math.floor(x / CELL), iy = Math.floor(y / CELL);
      if (ix < 0 || iy < 0 || ix >= NX || iy >= NY) { hit = s * CELL; break; }
      if (CORE.truth[ix][iy] > 0.5) { hit = s * CELL; break; }
    }
    verts.push(a.x, a.y, z, a.x + dx * hit, a.y + dy * hit, z);
    c.setHSL(((r.k % 144) / 144), 0.8, 0.55);
    cols.push(c.r, c.g, c.b, c.r, c.g, c.b);
  });
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.Float32BufferAttribute(verts, 3));
  geo.setAttribute("color", new THREE.Float32BufferAttribute(cols, 3));
  g.add(new THREE.LineSegments(geo, new THREE.LineBasicMaterial({
    vertexColors: true, transparent: true, opacity: 0.30 })));
  return g;
}

function buildFormation() {
  const g = new THREE.Group();
  FORM.forEach(f => {
    const col = f.color;
    const s = new THREE.Mesh(new THREE.SphereGeometry(0.055),
      new THREE.MeshStandardMaterial({ color: col, emissive: new THREE.Color(col).multiplyScalar(0.3) }));
    s.position.set(f.x, f.y, 0.10); g.add(s);
    const stem = new THREE.Mesh(new THREE.CylinderGeometry(0.005, 0.005, 0.18),
      new THREE.MeshBasicMaterial({ color: col }));
    stem.position.set(f.x, f.y, 0.19); g.add(stem);
    const l = label(`${f.name} c=${fmt(f.coupling,3)} κ=${fmt(f.kappa,3)}`, "#" + col.toString(16).padStart(6, "0"), 0.95);
    l.position.set(f.x, f.y, 0.34); g.add(l);
    const line = new THREE.Line(new THREE.BufferGeometry().setFromPoints(
      [new THREE.Vector3(f.x, f.y, 0.10), new THREE.Vector3(ORIGIN.x, ORIGIN.y, 0.03)]),
      new THREE.LineBasicMaterial({ color: col, transparent: true, opacity: 0.35 }));
    g.add(line);
  });
  return g;
}

function buildVolume() {
  const g = new THREE.Group();
  const r = 0.60;
  const cyl = new THREE.Mesh(new THREE.CylinderGeometry(r, r, 1.6, 56, 1, true),
    new THREE.MeshStandardMaterial({ color: 0xffd700, transparent: true, opacity: 0.10, side: THREE.DoubleSide }));
  cyl.position.set(ORIGIN.x, ORIGIN.y, 0.8); g.add(cyl);
  const disc = new THREE.Mesh(new THREE.CircleGeometry(r, 56),
    new THREE.MeshBasicMaterial({ color: 0xffd700, transparent: true, opacity: 0.16, side: THREE.DoubleSide }));
  disc.rotation.x = -Math.PI/2; disc.position.set(ORIGIN.x, ORIGIN.y, 0.012); g.add(disc);
  const ring = new THREE.Mesh(new THREE.RingGeometry(r - 0.01, r, 64),
    new THREE.MeshBasicMaterial({ color: 0xffd700, transparent: true, opacity: 0.8, side: THREE.DoubleSide }));
  ring.rotation.x = -Math.PI/2; ring.position.set(ORIGIN.x, ORIGIN.y, 0.014); g.add(ring);
  const pin = new THREE.Mesh(new THREE.SphereGeometry(0.05),
    new THREE.MeshStandardMaterial({ color: 0xffd700, emissive: 0x9a7a00 }));
  pin.position.set(ORIGIN.x, ORIGIN.y, 0.06); g.add(pin);
  const l = label(`THE BUILD ORIGIN (${fmt(ORIGIN.x,3)}, ${fmt(ORIGIN.y,3)}) · the clearance ${fmt(ORIGIN.clearance_pct,1)}%`, "#ffd700", 1.15);
  l.position.set(ORIGIN.x, ORIGIN.y, 0.34); g.add(l);
  return g;
}

function buildLocation() {
  const g = new THREE.Group();
  const q = LOC.quasi_neuron;
  const fx = LOC.fix_xy_m[0], fy = LOC.fix_xy_m[1];
  const s = new THREE.Mesh(new THREE.SphereGeometry(0.075),
    new THREE.MeshStandardMaterial({ color: 0x7fe28f, emissive: 0x2a7a3a }));
  s.position.set(fx, fy, 0.12); g.add(s);
  [0.14, 0.22, 0.30].forEach((r, i) => {
    const ring = new THREE.Mesh(new THREE.RingGeometry(r, r + 0.012, 48),
      new THREE.MeshBasicMaterial({ color: 0x7fe28f, transparent: true, opacity: 0.7 - i * 0.2, side: THREE.DoubleSide }));
    ring.rotation.x = -Math.PI/2; ring.position.set(fx, fy, 0.05 + i * 0.01); g.add(ring);
  });
  const l = label(`THE QUASI-NEURON · golden ${Number(q.golden_index).toFixed(0)} · rung ${fmt(q.ladder_rung,3)} · C=${fmt(q.coherence,5)}`, "#7fe28f", 1.25);
  l.position.set(fx, fy, 0.42); g.add(l);
  return g;
}

function buildDrivePaths() {
  const g = new THREE.Group();
  SENS.drive_paths.forEach((p, i) => {
    if (p.length < 2) return;
    const col = FORM[i] ? FORM[i].color : 0xffffff;
    g.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(
      p.map(q => new THREE.Vector3(q[0], q[1], 0.09))),
      new THREE.LineBasicMaterial({ color: col, transparent: true, opacity: 0.8 })));
    const e = p[p.length - 1];
    const m = new THREE.Mesh(new THREE.SphereGeometry(0.025),
      new THREE.MeshBasicMaterial({ color: col }));
    m.position.set(e[0], e[1], 0.09); g.add(m);
  });
  return g;
}

function buildMultipath() {
  const g = new THREE.Group();
  const nx = LOC.node_xy_m[0], ny = LOC.node_xy_m[1];
  SENS.multipath.forEach(mp => {
    const a = ANCHORS[mp.anchor];
    g.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(
      [new THREE.Vector3(a.x, a.y, 0.12), new THREE.Vector3(nx, ny, 0.12)]),
      new THREE.LineBasicMaterial({ color: 0xff9a5a, transparent: true, opacity: 0.7 })));
    const img = new THREE.Mesh(new THREE.OctahedronGeometry(0.055),
      new THREE.MeshStandardMaterial({ color: 0xff9a5a, emissive: 0x7a3a1a }));
    img.position.set(mp.image_x_m, mp.image_y_m, 0.12); g.add(img);
    g.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(
      [new THREE.Vector3(nx, ny, 0.12), new THREE.Vector3(mp.image_x_m, mp.image_y_m, 0.12)]),
      new THREE.LineBasicMaterial({ color: 0xff9a5a, transparent: true, opacity: 0.35 })));
  });
  const l = label("the multi-path (the direct + the one-wall bounce)", "#ff9a5a", 1.1);
  l.position.set(W/2, 0.25, 0.5); g.add(l);
  return g;
}

// the room's shell (the floor, the grid, the mapped occupancy, the truth ghost)
function buildRoom() {
  const g = new THREE.Group();
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(W, D),
    new THREE.MeshStandardMaterial({ color: 0x141a20, roughness: 0.95 }));
  floor.position.set(W/2, D/2, 0); g.add(floor);
  const grid = new THREE.GridHelper(W, W / CELL, 0x233038, 0x1a2229);
  grid.rotation.x = Math.PI/2; grid.position.set(W/2, D/2, 0.002); g.add(grid);
  // the mapped occupancy (the ears' estimate): the occupied boxes, the unknown slabs
  const wallMat = new THREE.MeshStandardMaterial({ color: 0x3a4048, roughness: 0.9 });
  const furnMat = new THREE.MeshStandardMaterial({ color: 0x7a4f2a, roughness: 0.85 });
  const unkMat = new THREE.MeshStandardMaterial({ color: 0x1c2126, roughness: 0.95, transparent: true, opacity: 0.5 });
  for (let ix = 0; ix < NX; ix++) for (let iy = 0; iy < NY; iy++) {
    const v = CORE.map[ix][iy], x = (ix + 0.5) * CELL, y = (iy + 0.5) * CELL;
    const border = ix === 0 || iy === 0 || ix === NX - 1 || iy === NY - 1;
    if (v > 0.55) {
      const h = border ? RH : 0.75;
      const b = new THREE.Mesh(new THREE.BoxGeometry(CELL * 0.98, CELL * 0.98, h), border ? wallMat : furnMat);
      b.position.set(x, y, h / 2); g.add(b);
    } else if (v >= 0.45 && v <= 0.55) {
      const b = new THREE.Mesh(new THREE.BoxGeometry(CELL * 0.98, CELL * 0.98, 0.02), unkMat);
      b.position.set(x, y, 0.01); g.add(b);
    }
  }
  // the ground truth (the declared room) — the ghost wireframe
  for (let ix = 0; ix < NX; ix++) for (let iy = 0; iy < NY; iy++) {
    if (CORE.truth[ix][iy] > 0.5) {
      const h = (ix === 0 || iy === 0 || ix === NX - 1 || iy === NY - 1) ? RH : 0.75;
      const e = new THREE.LineSegments(
        new THREE.EdgesGeometry(new THREE.BoxGeometry(CELL * 0.96, CELL * 0.96, h)),
        new THREE.LineBasicMaterial({ color: 0x2a4a3a, transparent: true, opacity: 0.5 }));
      e.position.set((ix + 0.5) * CELL, (iy + 0.5) * CELL, h / 2); g.add(e);
    }
  }
  return g;
}

function renderFallback(err) {
  el("fallback").style.display = "block";
  el("hint").style.display = "none";
  const cv = el("fbc"), dpr = window.devicePixelRatio || 1;
  cv.width = innerWidth * dpr; cv.height = innerHeight * dpr;
  const g = cv.getContext("2d"); g.scale(dpr, dpr);
  const s = Math.min(innerWidth / (W + 0.6), innerHeight / (D + 0.6));
  const ox = (innerWidth - W * s) / 2, oy = (innerHeight - D * s) / 2;
  const X = x => ox + x * s, Y = y => oy + (D - y) * s;
  g.fillStyle = "#0b0d10"; g.fillRect(0, 0, innerWidth, innerHeight);
  g.fillStyle = "#141a20"; g.fillRect(ox, oy, W * s, D * s);
  // the free volume
  g.fillStyle = "rgba(47,111,79,.25)";
  for (let ix = 0; ix < NX; ix++) for (let iy = 0; iy < NY; iy++)
    if (isFree(ix, iy)) g.fillRect(X(ix * CELL), Y((iy + 1) * CELL), CELL * s, CELL * s);
  // the node field
  const rungMin = NF.addresses.rung_min, rungMax = NF.addresses.rung_max;
  NF.nodes.forEach(n => {
    const br = (n.ladder_rung - rungMin) / Math.max(1e-9, rungMax - rungMin);
    const hue = ((n.golden_index % 144) / 144) * 360;
    g.fillStyle = `hsl(${hue},85%,${30 + 34 * br}%)`;
    const r = (0.014 + 0.055 * Math.sqrt((n.radial_rank + 0.5) / NF.nodes.length)) * s;
    g.globalAlpha = n.feature === "free" ? 0.95 : 0.4;
    g.beginPath(); g.arc(X(n.x), Y(n.y), Math.max(0.6, r), 0, 7); g.fill();
  });
  g.globalAlpha = 1;
  // the beams
  g.strokeStyle = "rgba(127,212,255,.16)"; g.lineWidth = 1;
  SENS.beam_rungs.forEach(r => {
    const a = ANCHORS[r.anchor], th = r.theta_rad;
    g.beginPath(); g.moveTo(X(a.x), Y(a.y));
    g.lineTo(X(a.x + Math.cos(th) * 5), Y(a.y + Math.sin(th) * 5)); g.stroke();
  });
  // the obstacles
  GEO.obstacles.forEach(o => {
    const [sx, sy] = o.span_m, cx = o.centroid_m[0], cy = o.centroid_m[1];
    g.strokeStyle = FEATURE_COLORS[o.label] || "#fff"; g.lineWidth = 1.5;
    g.strokeRect(X(cx - sx/2), Y(cy + sy/2), sx * s, sy * s);
  });
  // the medial disc
  const dc = GEO.clearance.disc_cell, dr = GEO.clearance.disc_radius_m;
  g.strokeStyle = "#ffd700"; g.lineWidth = 1.5;
  g.beginPath(); g.arc(X((dc[0]+0.5)*CELL), Y((dc[1]+0.5)*CELL), dr * s, 0, 7); g.stroke();
  // the formation
  FORM.forEach(f => {
    g.fillStyle = "#" + f.color.toString(16).padStart(6, "0");
    g.beginPath(); g.arc(X(f.x), Y(f.y), 4, 0, 7); g.fill();
  });
  // the origin + the quasi-neuron
  g.fillStyle = "#ffd700"; g.beginPath(); g.arc(X(ORIGIN.x), Y(ORIGIN.y), 5, 0, 7); g.fill();
  g.fillStyle = "#7fe28f"; g.beginPath(); g.arc(X(LOC.fix_xy_m[0]), Y(LOC.fix_xy_m[1]), 5, 0, 7); g.fill();
  g.fillStyle = "#8a94a0"; g.font = "12px Consolas,monospace";
  g.fillText("the 2D fallback — " + (err ? String(err).slice(0, 120) : "Three.js is unreachable"), ox, oy - 8);
}

async function main3D() {
  const [T, OC] = await Promise.all([
    import("three"), import("three/addons/controls/OrbitControls.js")]);
  THREE = T; OrbitControls = OC.OrbitControls;
  renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.setSize(innerWidth, innerHeight);
  document.body.appendChild(renderer.domElement);
  scene = new THREE.Scene();
  scene.background = new THREE.Color(0x0b0d10);
  scene.fog = new THREE.Fog(0x0b0d10, 9, 22);
  camera = new THREE.PerspectiveCamera(55, innerWidth / innerHeight, 0.05, 80);
  camera.position.set(6.4, -5.0, 4.8); camera.up.set(0, 0, 1);
  controls = new OrbitControls(camera, renderer.domElement);
  controls.target.set(W / 2, D / 2, 0.5);
  scene.add(new THREE.AmbientLight(0x8899aa, 0.75));
  const dl = new THREE.DirectionalLight(0xffffff, 0.95); dl.position.set(3, -4, 7); scene.add(dl);

  groups.room = buildRoom();
  groups.node = buildNodeField();
  groups.modes = buildModeBars();
  groups.geom = buildGeometry();
  groups.anch = buildAnchors();
  groups.beams = buildBeams();
  groups.form = buildFormation();
  groups.vol = buildVolume();
  groups.loc = buildLocation();
  groups.drive = buildDrivePaths();
  groups.mp = buildMultipath();
  Object.values(groups).forEach(gr => scene.add(gr));

  const bind = (id, grp) => {
    const e = el(id);
    e.addEventListener("change", () => { grp.visible = e.checked; });
    grp.visible = e.checked;
  };
  bind("lyrNode", groups.node); bind("lyrModes", groups.modes);
  bind("lyrLoc", groups.loc); bind("lyrGeom", groups.geom);
  bind("lyrBeams", groups.beams); bind("lyrAnch", groups.anch);
  bind("lyrForm", groups.form); bind("lyrVol", groups.vol);
  bind("lyrDrive", groups.drive); bind("lyrMp", groups.mp);
  el("lyrModes").addEventListener("change", () => { el("modes").style.display = el("lyrModes").checked ? "" : "none"; });

  addEventListener("resize", () => {
    camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix();
    renderer.setSize(innerWidth, innerHeight); drawModes();
  });
  (function animate() { requestAnimationFrame(animate); controls.update(); renderer.render(scene, camera); })();
}

// ---------------------------------------------------------------------------
populatePanel();
populateLayers();
populateLegend();
populateFooter();
drawModes();
let THREE, OrbitControls;
const ROOM_DIAGONAL = Math.hypot(W, D);
main3D().catch(err => { renderFallback(err); populateFooter(); });
</script>
</body>
</html>
"""


def main() -> int:
    print("=" * 78)
    print("THE ROOM MODEL — the field sensors' picture of the room")
    print("=" * 78)

    # --- run the sensors (seed 1900) through the model's data path -----------
    try:
        mdl = build_model()
    except ValueError as exc:
        # the honest refusal: a missing/empty map is ABSENT, never a zeros array
        print(f"REFUSED: {exc}")
        return 1
    core = mdl["core"]
    print(f"the sensor run (seed {mdl['meta']['seed']}): "
          f"{int(core['beams'])} beams, the accuracy {core['accuracy_pct']:.1f}%")
    print(f"  the node field {int(core['node_field']['n_nodes'])} nodes; the modes "
          f"{int(core['mode_spectrum']['n_modes'])}; the beams "
          f"{len(core['sensors']['beam_rungs'])} rungs")
    print(f"  the medial disc r {core['geometry']['clearance']['disc_radius_m']:.4f} m; "
          f"the obstacles "
          f"{[(o['label'], o['span_cells']) for o in core['geometry']['obstacles']]}")
    print(f"  the quasi-neuron ({core['location']['fix_xy_m'][0]:.4f}, "
          f"{core['location']['fix_xy_m'][1]:.4f}) m, the coherence "
          f"{core['location']['quasi_neuron']['coherence']:.6f}, the feature "
          f"{core['location']['layout_meaning']['feature']}")
    print(f"  the digest {mdl['digest'][:16]}... ({len(mdl['digest'])} hex)")

    # --- write the HTML ------------------------------------------------------
    data = dict(mdl)
    data["display"] = {
        "title": "THE ROOM MODEL — the field sensors",
        "feature_colors": {"free": "#7fe28f", "wall": "#8a94a0",
                           "desk": "#c98a4a", "bench": "#b06a3a"},
    }
    payload = json.dumps(data, separators=(",", ":")).replace("</", "<\\/")
    html = TEMPLATE.replace("__DATA__", payload)
    out = os.path.join(NB_ROOT, "data", "ROOM_MODEL.html")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(html)
    print(f"\nthe room model: {out}  ({os.path.getsize(out)/1024:.1f} KB)")
    print(f"the layers: {mdl['meta']['layers']}")
    print(f"the digest: {mdl['digest']}")

    # --- the seal ------------------------------------------------------------
    report = {
        "run": "THE HTML MODEL REBUILT + THE TOOLS HARDENED",
        "physics": ("corpus physics only; no conventional fallback. The XRF's "
                    "engine/ and sniffer/ are FROZEN and were only imported."),
        "room_model": {
            "seed": mdl["meta"]["seed"],
            "digest": mdl["digest"],
            "layers": mdl["meta"]["layers"],
            "accuracy_pct": core["accuracy_pct"],
            "beams": int(core["beams"]),
            "nodes": int(core["node_field"]["n_nodes"]),
            "modes": int(core["mode_spectrum"]["n_modes"]),
            "beam_rungs": len(core["sensors"]["beam_rungs"]),
            "anchors": len(core["anchors"]),
            "formation_slots": len(core["formation"]),
            "drive_paths": len(core["sensors"]["drive_paths"]),
            "multipath_terms": len(core["sensors"]["multipath"]),
            "medial_disc_m": core["geometry"]["clearance"]["disc_radius_m"],
            "obstacles": {o["label"]: o["span_cells"] for o in core["geometry"]["obstacles"]},
            "fundamentals_hz": core["mode_spectrum"]["fundamentals"],
            "dimensional_readout_m": {k: core["mode_spectrum"]["dimensional_readout"][k]
                                      for k in ("Lx_m", "Ly_m", "Lz_m")},
            "fix_xy_m": core["location"]["fix_xy_m"],
            "quasi_neuron": core["location"]["quasi_neuron"],
            "build_origin_m": [core["origin"]["x"], core["origin"]["y"]],
            "clearance_pct": core["origin"]["clearance_pct"],
            "law": mdl["meta"]["law"],
        },
        "html": {"file": "ROOM_MODEL.html",
                 "bytes": os.path.getsize(out),
                 "self_verifying_footer": ("the model's data digest is recomputed "
                                           "in JavaScript and compared to the "
                                           "sensor run's digest"),
                 "fallback": "the 2D top-down canvas when the Three.js CDN is unreachable"},
        "absent": ["the physical room (the map is the declared bench room)",
                   "the full 816D carrier basis (the scalar 0033 glyph is the projection)",
                   "the hardware-gated CSI frames (the phase channel is simulated)"],
    }
    rc = NB._seal_report(report, "NANOBOT_CHAIN.jsonl")
    print(f"\nsealed: seq {rc['seq']}  hash {rc['hash'][:16]}...  -> NANOBOT_CHAIN.jsonl")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
