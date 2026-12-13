// ═══════════════════════════════════════════════════════════
// PHI-BED CONSOLE — anatomy_geom.mjs
// The pure anatomy geometry (the plan's P3b): the mm<->canvas transform, the
// pointer-anchored zoom, the structure hit-test, and the nanobot verdict
// colours + detail.  NO DOM, NO clock, NO randomness — a pure module the
// node proving test (tests/test_anatomy_zoom.mjs) exercises directly, and
// app.js imports for the canvas.
//
// The transform is {s, ox, oy}:  canvas_x = mm_x * s + ox
//                                 canvas_y = oy - mm_z * s   (z up -> y down)
// ═══════════════════════════════════════════════════════════

export const ABSENT = '[ABSENT]';

// The verdict colours — the renderWatchDots discipline: WORKING lit, the
// other roster states dim.  A missing/unknown state reads dim (never a
// fabricated verdict).
export const VERDICT_LIT = 'WORKING';
export const VERDICT_COLOURS = {
  WORKING: '#f5d77a',
  IN_FLIGHT: 'rgba(138,126,106,0.55)',
  RETURNED: 'rgba(138,126,106,0.55)',
  ISSUED: 'rgba(138,126,106,0.55)',
};
export const DIM_COLOUR = VERDICT_COLOURS.RETURNED;

// The zoom band (a factor of the FIT scale): the plate cannot zoom out past
// the fit, nor in past 8x.
export const ZOOM_MAX_FACTOR = 8;

/** The fit transform: the bounds scaled to the canvas with a pad. */
export function fitTransform(boundsMm, width, height, pad = 12) {
  const b = boundsMm;
  const s = Math.min((width - 2 * pad) / (b[1][0] - b[0][0]),
                     (height - 2 * pad) / (b[1][1] - b[0][1]));
  return { s, ox: pad - b[0][0] * s, oy: pad + b[1][1] * s };
}

/** The mm point under a canvas point. */
export function mmFromCanvas(t, px, py) {
  return { x: (px - t.ox) / t.s, z: (t.oy - py) / t.s };
}

/** The canvas point of an mm point. */
export function canvasFromMm(t, x, z) {
  return { px: x * t.s + t.ox, py: t.oy - z * t.s };
}

/** The pointer-anchored zoom: scale `t` by `factor` about the pointer.
 *
 * The mm point under the pointer is INVARIANT: it is read before the scale
 * and re-anchored after it, so the structure under the pointer does not move
 * while the plate grows.  The scale is clamped to [minScale, maxScale].
 */
export function zoomAbout(t, px, py, factor, minScale, maxScale) {
  const { x, z } = mmFromCanvas(t, px, py);
  const s = Math.min(maxScale, Math.max(minScale, t.s * factor));
  return { s, ox: px - x * s, oy: py + z * s };
}

/** The even-odd ray-casting point-in-polygon test (deterministic). */
export function pointInPoly(x, z, poly) {
  let inside = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const xi = poly[i][0], zi = poly[i][1];
    const xj = poly[j][0], zj = poly[j][1];
    if (((zi > z) !== (zj > z)) &&
        (x < (xj - xi) * (z - zi) / (zj - zi) + xi)) inside = !inside;
  }
  return inside;
}

/** The structure under the mm point (the server's structure_at rule):
 * the smallest projected bounds containing the point wins; an exact area tie
 * goes to the DEEPER (later) draw.  Returns {name, layer, area} or null. */
export function structureAt(payload, x, z) {
  let best = null;
  let bestKey = null;
  const structures = (payload && payload.structures) || [];
  for (let order = 0; order < structures.length; order++) {
    const st = structures[order];
    if (!st.polygons || !st.polygons.length || !st.bounds_mm) continue;
    let inside = false;
    for (const poly of st.polygons) {
      if (pointInPoly(x, z, poly)) { inside = true; break; }
    }
    if (!inside) continue;
    const b = st.bounds_mm;
    const area = Math.abs((b[1][0] - b[0][0]) * (b[1][1] - b[0][1]));
    const key = [Math.round(area * 1e6) / 1e6, -order];
    if (bestKey === null || key[0] < bestKey[0] ||
        (key[0] === bestKey[0] && key[1] < bestKey[1])) {
      bestKey = key;
      best = { name: st.name, layer: st.layer, area };
    }
  }
  return best;
}

/** The overlay's nanobots riding a named structure (the verdict as given). */
export function nanobotsAtStructure(overlay, name) {
  return ((overlay && overlay.nanobots) || []).filter((n) => n.structure === name);
}

/** The verdict colour: WORKING lit, every other state dim. */
export function verdictColour(state) {
  return VERDICT_COLOURS[state] || DIM_COLOUR;
}

/** The nanobot detail: the technique, the target rung, the measured reading.
 * A missing datum is [ABSENT] — never invented. */
export function nanobotDetail(n) {
  return {
    nanoid_id: (n && n.nanoid_id) || ABSENT,
    technique: (n && n.technique) || ABSENT,
    rung: (n && typeof n.rung === 'number') ? n.rung : ABSENT,
    reading: (n && typeof n.reading === 'number') ? n.reading : ABSENT,
    verdict: (n && n.verdict) || ABSENT,
  };
}

// ═══════════════════════════════════════════════════════════
// The HOLOGRAPHIC REGROWTH (the plan's P3c): the growth row is the
// family-H render's OWN closure + heal_delta, bound to the anatomy by
// the rung correspondence; the grown ring is the structure's OWN
// polygons dilated by the growth.  The growth is VISIBLE; the
// mechanism is NEVER rendered (the payload carries the work only).
// ═══════════════════════════════════════════════════════════

/** The regrowth hue (the new tissue; distinct from every base layer). */
export const GROWTH_COLOUR = 'rgba(127,224,160,0.55)';
export const GROWTH_STROKE = 'rgba(127,224,160,0.9)';

/** The growth row for a structure name, or null (absent is spoken).  A row
 * with no polygons is a coherent structure (a real zero growth) or an absent
 * one — the detail speaks which. */
export function growthAtStructure(regrowth, name) {
  const rows = (regrowth && regrowth.growth && regrowth.growth.structures) || [];
  return rows.find((r) => r.name === name) || null;
}

/** The growth detail: the closure + the heal delta + the growth (the work;
 * a missing datum is [ABSENT] — never invented). */
export function growthDetail(row) {
  return {
    closure: (row && typeof row.closure === 'number') ? row.closure : ABSENT,
    heal_delta: (row && typeof row.heal_delta === 'number') ? row.heal_delta : ABSENT,
    growth_mm: (row && typeof row.growth_mm === 'number') ? row.growth_mm : ABSENT,
  };
}

/** Scale one ring about its OWN centroid by `ratio` (deterministic). */
export function scaleRing(poly, ratio) {
  let cx = 0, cz = 0;
  for (const p of poly) { cx += p[0]; cz += p[1]; }
  cx /= poly.length; cz /= poly.length;
  return poly.map(([x, z]) => [cx + (x - cx) * ratio, cz + (z - cz) * ratio]);
}

/** The regrown ring's canvas path parts: the GROWN ring (outer) + the base
 * structure's OWN polygons (the holes).  The new tissue is the shell between
 * them; the canvas fills it even-odd. */
export function growthRingPolys(row, baseStructure) {
  return {
    outer: (row && row.polygons) || [],
    holes: (baseStructure && baseStructure.polygons) || [],
  };
}
