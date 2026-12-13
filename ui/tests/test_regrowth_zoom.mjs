// ═══════════════════════════════════════════════════════════
// PHI-BED CONSOLE — tests/test_regrowth_zoom.mjs
// The HOLOGRAPHIC REGROWTH's proving test (the plan's P3c).
//
//   * the growth row is found by the structure's name, and the growth detail
//     carries the closure + the heal delta (the work; [ABSENT] for a missing
//     datum, never invented);
//   * the grown ring lies OUTSIDE the base ring (the growth is VISIBLE) and
//     the grown bounds strictly contain the base bounds;
//   * the ZOOM INTEGRATION: the growth geometry is in mm and is drawn through
//     the SAME anatomyTransform, so a pointer-anchored zoom scales the growth
//     exactly as it scales the plate (the mm point under the pointer is
//     invariant; the canvas distance from the pointer multiplies by the zoom).
//
// Run:  node tests/test_regrowth_zoom.mjs
// ═══════════════════════════════════════════════════════════
import assert from 'node:assert/strict';
import {
  ABSENT,
  fitTransform,
  mmFromCanvas,
  canvasFromMm,
  zoomAbout,
  structureAt,
  growthAtStructure,
  growthDetail,
  scaleRing,
  growthRingPolys,
  GROWTH_COLOUR,
} from '../anatomy_geom.mjs';

const BOUNDS = [[-334.0, -78.0], [333.0, 1642.0]];
const fit = fitTransform(BOUNDS, 600, 600, 12);

// A base structure + its growth row (the closure-driven dilation of the base).
const base = {
  concept_id: 'FMA7088', name: 'heart', layer: 'organ',
  bounds_mm: [[-57.8, -52.3], [57.8, 52.3]],
  polygons: [[[-57.8, -52.3], [57.8, -52.3], [57.8, 52.3], [-57.8, 52.3]]],
};
const RATIO = 1.16;
const row = {
  concept_id: 'FMA7088', name: 'heart', layer: 'organ', rung: 5,
  closure: 0.5, heal_delta: 0.123, growth_mm: 9.0, growth_ratio: RATIO,
  anchor_mm: [0.0, 0.0],
  base_bounds_mm: base.bounds_mm,
  grown_bounds_mm: [[-66.0, -59.0], [66.0, 59.0]],
  polygons: [scaleRing(base.polygons[0], RATIO)],
};

// 1. the growth row is found by name; the detail's [ABSENT] path
const regrowth = { growth: { structures: [row] } };
assert.equal(growthAtStructure(regrowth, 'heart').concept_id, 'FMA7088');
assert.equal(growthAtStructure(regrowth, 'spleen'), null);
assert.equal(growthAtStructure(null, 'heart'), null);
const d = growthDetail(row);
assert.equal(d.closure, 0.5);
assert.equal(d.heal_delta, 0.123);
assert.equal(d.growth_mm, 9.0);
assert.equal(growthDetail(null).closure, ABSENT);
assert.equal(growthDetail({ name: 'x' }).heal_delta, ABSENT);
assert.equal(growthDetail({ name: 'x' }).growth_mm, ABSENT);
assert.ok(GROWTH_COLOUR && GROWTH_COLOUR.length > 0);

// 2. the grown ring lies OUTSIDE the base ring (the growth is visible)
const ring = growthRingPolys(row, base);
assert.equal(ring.outer.length, 1);
assert.equal(ring.holes.length, 1);
const grown = ring.outer[0];
const basePoly = base.polygons[0];
// the grown ring is a strict expansion: its bounds strictly contain the base
const gb = {
  loX: Math.min(...grown.map((p) => p[0])),
  loZ: Math.min(...grown.map((p) => p[1])),
  hiX: Math.max(...grown.map((p) => p[0])),
  hiZ: Math.max(...grown.map((p) => p[1])),
};
assert.ok(gb.loX < base.bounds_mm[0][0], 'the growth extends left');
assert.ok(gb.loZ < base.bounds_mm[0][1], 'the growth extends down');
assert.ok(gb.hiX > base.bounds_mm[1][0], 'the growth extends right');
assert.ok(gb.hiZ > base.bounds_mm[1][1], 'the growth extends up');
// the grown ring differs from the base ring (never a no-op)
assert.notDeepEqual(grown, basePoly);
// the ring's holes are the base polygons (the new tissue is the shell)
assert.deepEqual(ring.holes, base.polygons);

// 3. the zoom integration: the growth scales with anatomyTransform
// (the pointer is pinned at the structure's OWN centre, so the naming is
// zoom-invariant there and the growth's canvas extent doubles under the zoom)
const focusMm = { x: 0.0, z: 0.0 };
const focusCanvas = canvasFromMm(fit, focusMm.x, focusMm.z);
const px = focusCanvas.px, py = focusCanvas.py;
const zoomed = zoomAbout(fit, px, py, 2.0, fit.s, fit.s * 8);
assert.ok(Math.abs(zoomed.s - fit.s * 2.0) < 1e-12, 'the scale doubles');
// the mm point under the pointer is INVARIANT (the naming stays put)
const mmBefore = mmFromCanvas(fit, px, py);
const mmAfter = mmFromCanvas(zoomed, px, py);
assert.ok(Math.abs(mmAfter.x - mmBefore.x) < 1e-9, 'x invariant at the pointer');
assert.ok(Math.abs(mmAfter.z - mmBefore.z) < 1e-9, 'z invariant at the pointer');
// a growth vertex's canvas distance from the pointer multiplies by the zoom
const vertex = grown[0];
const cFit = canvasFromMm(fit, vertex[0], vertex[1]);
const cZoom = canvasFromMm(zoomed, vertex[0], vertex[1]);
const dFit = Math.hypot(cFit.px - px, cFit.py - py);
const dZoom = Math.hypot(cZoom.px - px, cZoom.py - py);
assert.ok(Math.abs(dZoom - 2.0 * dFit) < 1e-6, 'the growth scales with the zoom');
// the growth's canvas bounding box doubles in extent under the zoom
const canvasBox = (t) => {
  const pts = grown.map((p) => canvasFromMm(t, p[0], p[1]));
  const xs = pts.map((p) => p.px), ys = pts.map((p) => p.py);
  return Math.max(...xs) - Math.min(...xs) + Math.max(...ys) - Math.min(...ys);
};
const boxFit = canvasBox(fit);
const boxZoom = canvasBox(zoomed);
assert.ok(Math.abs(boxZoom - 2.0 * boxFit) < 1e-6, 'the growth box doubles');

// 4. the naming is zoom-invariant (the growth rides the same plate)
const namedAtFit = structureAt({ structures: [base] }, mmBefore.x, mmBefore.z);
const namedAtZoom = structureAt({ structures: [base] }, mmAfter.x, mmAfter.z);
assert.equal(namedAtFit.name, 'heart');
assert.equal(namedAtZoom.name, 'heart');

console.log('[test_regrowth_zoom] PASS (4/4) — the growth row + detail [ABSENT], the visible grown ring, the zoom-scaled growth on the shared transform, and the zoom-invariant naming');
