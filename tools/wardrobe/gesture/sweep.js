/* Offline probes for the actual deforming renderer, independent of character IDs. */
(function (root) {
  "use strict";
  const det = (v, i, j, k) => (v[j] - v[i]) * (v[k + 1] - v[i + 1]) - (v[j + 1] - v[i + 1]) * (v[k] - v[i]);
  function instrument(core, rig, data, originalVertices) {
    const ids = core.getModel().drawables.ids,
      describe = (i) => ids[i].slice(data.prefix.length);
    const [, , ox, oy, px] = data.canvas,
      byName = (id) => ids.indexOf(data.prefix + id);
    const visible = (i) => core.getDrawableDynamicFlagIsVisible(i) && core.getDrawableOpacity(i) > 0.001;
    const palm = new Set(data.arms.map((a) => byName(a.palm))),
      baseline = [];
    const report = {
      frames: 0,
      triangles: 0,
      handTriangles: 0,
      contacts: 0,
      supports: 0,
      maxContact: 0,
      peakSpeed: 0,
      issues: 0,
      examples: [],
    };
    const seen = new Set(),
      scratch = new Uint8Array(ids.length);
    let last = null;
    function stack() {
      const order = core.getDrawableRenderOrders();
      if (order.length !== ids.length) throw Error("stack length");
      scratch.fill(0);
      for (const z of order) {
        if (z < 0 || z >= order.length || scratch[z]) throw Error("invalid stack");
        scratch[z] = 1;
      }
      return order;
    }
    function bind() {
      last = null;
      stack();
      for (let i = 0; i < ids.length; i++) {
        baseline[i] = visible(i) && !palm.has(i) ? core.getDrawableVertices(i).slice() : null;
      }
    }
    function sample(replay) {
      const order = stack();
      report.frames++;
      function issue(test, name, detail) {
        const id = [test, name].join("/");
        report.issues++;
        if (seen.has(id)) return;
        seen.add(id);
        if (report.examples.length < 32) report.examples.push({ replay, test, name, detail });
      }
      for (let i = 0; i < ids.length; i++) {
        if (!visible(i)) continue;
        const v = core.getDrawableVertices(i),
          tri = core.getDrawableVertexIndices(i),
          base = baseline[i];
        if (
          v.length !== core.getDrawableVertexUvs(i).length ||
          v.length !== core.getDrawableVertexCount(i) * 2 ||
          tri.length !== core.getDrawableVertexIndexCount(i)
        )
          throw Error("bad topology " + describe(i));
        for (let j = 0; j < v.length; j++)
          if (!Number.isFinite(v[j])) throw Error("non-finite vertex " + describe(i));
        if (!base) continue;
        if (base.length !== v.length) throw Error("topology changed within a gesture " + describe(i));
        for (let j = 0; j < tri.length; j += 3) {
          const a = tri[j] * 2,
            b = tri[j + 1] * 2,
            c = tri[j + 2] * 2;
          const orig = det(base, a, b, c);
          if (Math.abs(orig) * px * px < 0.8) continue;
          const ratio = det(v, a, b, c) / orig;
          report.triangles++;
          if (!(ratio >= 0.12 && ratio <= 2.4)) issue("area", describe(i), [j / 3, ratio]);
        }
      }
      const wrist = {};
      let drift = Infinity;
      for (const a of Object.values(rig.arms)) {
        const k = a.s,
          ankle = data.legs[k].toe;
        const pt = rig.project(...ankle, "foot" + k);
        drift = Math.min(drift, Math.hypot(pt[0] - ankle[0], pt[1] - ankle[1]));
        wrist[k] = [a.wristX, a.wristY];
        if (last && replay.ms > last.ms) {
          const prev = last.wrist[k];
          const speed =
            (Math.hypot(a.wristX - prev[0], a.wristY - prev[1]) * 1000) / data.unit / (replay.ms - last.ms);
          report.peakSpeed = Math.max(report.peakSpeed, speed);
          if (speed > 12) issue("wrist discontinuity", k, speed);
        }
        const layers = a.profile.panels,
          slot = (p) => byName(p.slot);
        const rest = layers.find((p) => p.part === "relaxed");
        if (Number(visible(a.palm)) + Number(visible(slot(rest))) !== 1) issue("hand count", k);
        const wristPanel = layers.find((p) => p.part === "fore" && p.src === a.profile.skin);
        const handSlot = visible(a.palm) ? a.palm : slot(rest);
        if (order[slot(wristPanel)] >= order[handSlot]) issue("palm order", k);
        for (const p of layers) {
          const i = slot(p);
          if (!visible(i)) continue;
          if (p.part === "cuff" && order[i] >= order[slot(wristPanel)]) issue("rear rim above arm", p.src);
          if (p.part === "fore" && p.src !== a.profile.skin && order[i] <= order[handSlot])
            issue("front rim below hand", p.src);
        }
        // An oriented hand has no rest mesh. Compare it to its own texel area,
        // accounting for the handedness of the mapping and the local scale.
        if (visible(a.palm) && a.hand?.strips) {
          const v = core.getDrawableVertices(a.palm);
          const uv = core.getDrawableVertexUvs(a.palm);
          const tri = core.getDrawableVertexIndices(a.palm);
          const scale = -a.out * a.hand.scale[0] * a.hand.scale[1] * data.atlas[0] * data.atlas[1];
          for (let j = 0; j < tri.length; j += 3) {
            const x = tri[j] * 2,
              y = tri[j + 1] * 2,
              z = tri[j + 2] * 2;
            const source = det(uv, x, y, z) * scale;
            const area = det(v, x, y, z) * px * px;
            const ratio = area / source;
            report.handTriangles++;
            if (!(ratio >= 0.12 && ratio <= 2.4)) issue("palm area", k, [j / 3, ratio]);
          }
        }
        const goal = rig.player.contact?.[k];
        if (goal && goal.w >= 0.99999) {
          const v = originalVertices(byName(goal.mesh)),
            [i, j, h, b, c] = goal.row;
          const coord = (n) => v[i * 2 + n] * b + v[j * 2 + n] * c + v[h * 2 + n] * (1 - b - c);
          // Sample the torso before its triangle stream is split into painted sleeves.
          const target = rig.project(ox + px * coord(0), oy - px * coord(1));
          const error = Math.hypot(target[0] - a.wristX, target[1] - a.wristY);
          report.contacts++;
          report.maxContact = Math.max(report.maxContact, error);
          if (!(error < 1)) issue("wrist contact", k, error);
        }
      }
      if (!(drift < 0.1)) issue("planted support", "toe", drift);
      report.supports++;
      last = { wrist, ms: replay.ms };
      return order;
    }
    // Project a painted landmark (atlas pixels from the top left) through the
    // renderer's actual triangle stream. Useful for mirrored hands and props.
    function landmark(slot, x, y) {
      const uv = core.getDrawableVertexUvs(slot);
      const verts = core.getDrawableVertices(slot);
      const tri = core.getDrawableVertexIndices(slot);
      const u = x / data.atlas[0],
        v = 1 - y / data.atlas[1];
      for (let j = 0; j < tri.length; j += 3) {
        const a = tri[j] * 2,
          b = tri[j + 1] * 2,
          c = tri[j + 2] * 2;
        const area = det(uv, a, b, c);
        if (!area) continue;
        const dx = u - uv[a],
          dy = v - uv[a + 1];
        const w = (dx * (uv[c + 1] - uv[a + 1]) - dy * (uv[c] - uv[a])) / area;
        const z = (dy * (uv[b] - uv[a]) - dx * (uv[b + 1] - uv[a + 1])) / area;
        if (w < -1e-5 || z < -1e-5 || w + z > 1.00001) continue;
        const coord = (n) => (1 - w - z) * verts[a + n] + w * verts[b + n] + z * verts[c + n];
        return [ox + px * coord(0), oy - px * coord(1)];
      }
      throw Error("Off-mesh landmark on " + describe(slot) + " at " + [x, y]);
    }
    return { bind, stack, sample, report, landmark };
  }
  root.MotionValidator = { instrument };
})(globalThis);
