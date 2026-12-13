// ═══════════════════════════════════════════════════════════
// PHI-BED CONSOLE — tests/test_anatomy_zoom.mjs
// The ANATOMY overlay + zoom's proving test (the plan's P3b).
//
//   * the mm<->canvas transform round-trips;
//   * the pointer-anchored zoom is INVARIANT AT THE POINTER (the mm point
//     under the pointer is unchanged by the scale) and clamps to its band;
//   * the structure naming under zoom: the naming is a function of the mm
//     point, so an invariant mm point names the SAME structure after a zoom;
//   * the verdict colours: WORKING lit, the other roster states dim;
//   * the nanobot detail: technique + target rung + the measured reading, and
//     the [ABSENT] path for a missing datum (never an invented reading).
//
// Run:  node tests/test_anatomy_zoom.mjs
// ═══════════════════════════════════════════════════════════
import assert from 'node:assert/strict';
import {
  ABSENT,
  DIM_COLOUR,
  VERDICT_COLOURS,
  VERDICT_LIT,
  fitTransform,
  mmFromCanvas,
  canvasFromMm,
  zoomAbout,
  structureAt,
  nanobotsAtStructure,
  nanobotDetail,
  verdictColour,
} from '../anatomy_geom.mjs';

const BOUNDS = [[-100.0, -200.0], [100.0, 200.0]];

// 1. the transform round-trips mm <-> canvas
const fit = fitTransform(BOUNDS, 400, 400, 12);
assert.ok(Math.abs(fit.s - 0.94) < 1e-12, `fit scale ${fit.s}`);
assert.deepEqual(canvasFromMm(fit, -100.0, 200.0), { px: 12, py: 12 });
assert.deepEqual(canvasFromMm(fit, 100.0, -200.0), { px: 200, py: 388 });
for (const [x, z] of [[0.0, 0.0], [-37.5, 121.25], [99.0, -199.0]]) {
  const c = canvasFromMm(fit, x, z);
  const back = mmFromCanvas(fit, c.px, c.py);
  assert.ok(Math.abs(back.x - x) < 1e-9 && Math.abs(back.z - z) < 1e-9,
            `round trip ${x},${z}`);
}

// 2. the pointer-anchored zoom is INVARIANT AT THE POINTER
const mmFocus = { x: 5.0, z: -3.0 };
const focusCanvas = canvasFromMm(fit, mmFocus.x, mmFocus.z);
const px = focusCanvas.px, py = focusCanvas.py;
const before = mmFromCanvas(fit, px, py);
const zoomed = zoomAbout(fit, px, py, 2.0, fit.s, fit.s * 8);
assert.ok(Math.abs(zoomed.s - fit.s * 2.0) < 1e-12, 'the scale multiplies');
const after = mmFromCanvas(zoomed, px, py);
assert.ok(Math.abs(after.x - before.x) < 1e-9, 'x invariant at the pointer');
assert.ok(Math.abs(after.z - before.z) < 1e-9, 'z invariant at the pointer');
// the band clamps
const clamped = zoomAbout(fit, px, py, 100.0, fit.s, fit.s * 4);
assert.ok(Math.abs(clamped.s - fit.s * 4.0) < 1e-12, 'the zoom clamps');
const zoomedOut = zoomAbout(fit, px, py, 0.01, fit.s, fit.s * 8);
assert.ok(Math.abs(zoomedOut.s - fit.s) < 1e-12, 'the zoom cannot leave the fit');

// 3. the structure naming under zoom
const payload = {
  structures: [
    { concept_id: 'A', name: 'femur', layer: 'bone',
      bounds_mm: [[-10.0, -10.0], [10.0, 10.0]],
      polygons: [[[-10.0, -10.0], [10.0, -10.0], [10.0, 10.0], [-10.0, 10.0]]] },
    { concept_id: 'B', name: 'heart', layer: 'organ',
      bounds_mm: [[20.0, 20.0], [30.0, 30.0]],
      polygons: [[[20.0, 20.0], [30.0, 20.0], [30.0, 30.0], [20.0, 30.0]]] },
  ],
};
const mm = mmFromCanvas(zoomed, px, py);          // the same mm under the zoom
const namedAtFit = structureAt(payload, before.x, before.z);
const namedAtZoom = structureAt(payload, mm.x, mm.z);
assert.equal(namedAtFit.name, 'femur');
assert.equal(namedAtZoom.name, 'femur');          // the naming is zoom-invariant
assert.equal(structureAt(payload, 25.0, 25.0).name, 'heart');
assert.equal(structureAt(payload, 500.0, 500.0), null);

// 4. the verdict colours: WORKING lit, the others dim
assert.equal(VERDICT_LIT, 'WORKING');
assert.equal(verdictColour(VERDICT_LIT), VERDICT_COLOURS.WORKING);
assert.notEqual(VERDICT_COLOURS.WORKING, DIM_COLOUR);
for (const state of ['ISSUED', 'IN_FLIGHT', 'RETURNED']) {
  assert.equal(verdictColour(state), DIM_COLOUR, state);
  assert.notEqual(verdictColour(state), VERDICT_COLOURS.WORKING, state);
}
assert.equal(verdictColour('UNKNOWN-STATE'), DIM_COLOUR);

// 5. the nanobots at a structure + the detail's [ABSENT] path
const overlay = {
  nanobots: [
    { nanoid_id: 'N-ONE', structure: 'heart', verdict: 'WORKING',
      technique: 'internal-heal', rung: 5, reading: 0.851118546 },
    { nanoid_id: 'N-TWO', structure: 'heart', verdict: 'RETURNED',
      technique: 'external-heal', rung: 7, reading: '[ABSENT]' },
    { nanoid_id: 'N-THREE', structure: 'femur', verdict: 'IN_FLIGHT',
      technique: 'internal-heal', rung: 3, reading: null },
  ],
};
const heart = nanobotsAtStructure(overlay, 'heart');
assert.equal(heart.length, 2);
assert.deepEqual(heart.map((n) => n.nanoid_id), ['N-ONE', 'N-TWO']);
assert.equal(nanobotsAtStructure(overlay, 'brain').length, 0);

const d1 = nanobotDetail(heart[0]);
assert.equal(d1.technique, 'internal-heal');
assert.equal(d1.rung, 5);
assert.equal(d1.reading, 0.851118546);
const d2 = nanobotDetail(heart[1]);
assert.equal(d2.reading, ABSENT);               // the roster's own [ABSENT]
const d3 = nanobotDetail(overlay.nanobots[2]);
assert.equal(d3.reading, ABSENT);               // a null datum is [ABSENT]
const d4 = nanobotDetail({ nanoid_id: 'N-FOUR', structure: 'skin' });
assert.equal(d4.technique, ABSENT);             // a missing datum is [ABSENT]
assert.equal(d4.rung, ABSENT);
assert.equal(d4.reading, ABSENT);

console.log('[test_anatomy_zoom] PASS (5/5) — the transform round-trip, the pointer-invariant zoom, the zoom-invariant naming, the verdict colours, and the detail [ABSENT] path');
