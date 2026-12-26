/* Offline motion QA. Load after strands.js, never in the avatar player. */
((host) => {
  "use strict";
  function area(v, t, i) {
    const a = t[i] * 2,
      b = t[i + 1] * 2,
      c = t[i + 2] * 2;
    return (v[b] - v[a]) * (v[c + 1] - v[a + 1]) - (v[b + 1] - v[a + 1]) * (v[c] - v[a]);
  }
  const px = (v) => Math.round(v * 100000) / 100000;
  class Monitor {
    constructor(rig, data) {
      this.rig = rig;
      this.data = data;
      this.panels = data.panels.map((p) => ({
        name: p.name,
        triangles: p.indices.length / 3,
        flips: 0,
        min: Infinity,
        max: 0,
      }));
      this.orientation = [];
      this.maxRootError = 0;
      this.maxLengthError = 0;
      this.maxBend = 0;
      this.samples = 0;
      this.examples = [];
      this.bars = [];
      const ids = [];
      data.panels.forEach((p, i) => {
        for (const q of p.probes) {
          this.bars.push([i, q.root, q.tip]);
          let name = q.id,
            suffix = 2;
          while (ids.includes(name + ".root")) name = q.id + "#" + suffix++;
          ids.push(name + ".root", name + ".tip");
        }
      });
      this.trace = { format: "motion-2d/v1", unit: "px", pointIds: ids, frames: [] };
    }
    // Source arrays must be for THIS frame, already posed by the host.
    sample(timeMs, sources, record = true) {
      if (this.rig.last === null || sources.length !== this.panels.length)
        throw Error("Inactive or incomplete sample");
      if (record && this.trace.frames.length && timeMs <= this.trace.frames.at(-1).timeMs)
        throw Error("Non-monotonic sample");
      const { rig } = this,
        scale = 1 / rig.unit;
      for (let i = 0; i < rig.panels.length; i++) {
        const p = rig.panels[i],
          v = p.pose(sources[i], rig.unit),
          t = p.indices;
        const stats = this.panels[i];
        if (!this.samples) this.orientation[i] = p.base.slice();
        for (let j = 0; j < t.length; j += 3) {
          const a = area(this.orientation[i], t, j),
            b = area(v, t, j);
          const ratio = b / a;
          if (!Number.isFinite(ratio))
            throw Error("Invalid geometry: " + stats.name + " at " + timeMs + " ms");
          if (ratio <= 0) {
            stats.flips++;
            if (this.examples.length < 8) this.examples.push([timeMs, stats.name, j / 3, px(ratio)]);
          }
          stats.min = Math.min(stats.min, ratio);
          stats.max = Math.max(stats.max, ratio);
        }
        for (const q of p.free) {
          const step = q.stride * 2;
          const segment = (a, k) => Math.hypot(a[k] - a[k - step], a[k + 1] - a[k + 1 - step]);
          for (let k = q.root * 2 + step; k <= q.tip * 2; k += step) {
            const e = Math.abs(segment(v, k) / segment(p.base, k) - 1);
            if (!Number.isFinite(e)) throw Error("Degenerate lock segment");
            this.maxLengthError = Math.max(this.maxLengthError, e);
          }
        }
      }
      const points = [],
        targets = [];
      const read = (v, k) => ({ x: px(v[k] * scale), y: px(-v[k + 1] * scale) });
      for (const [index, root, tip] of this.bars) {
        const p = rig.panels[index];
        const delta = (k) =>
          Math.hypot(p.vertices[k * 2] - p.base[k * 2], p.vertices[k * 2 + 1] - p.base[k * 2 + 1]) *
          scale;
        this.maxRootError = Math.max(this.maxRootError, delta(root));
        this.maxBend = Math.max(this.maxBend, delta(tip));
        if (record)
          for (const k of [root, tip]) {
            points.push(read(p.vertices, k * 2));
            targets.push(read(p.base, k * 2));
          }
      }
      if (record) this.trace.frames.push({ timeMs, points, targets });
      this.samples++;
    }
    summary() {
      const issues = [];
      if (!this.samples) issues.push("No frame sampled");
      if (this.panels.some((p) => p.flips)) issues.push("Inverted triangles");
      if (this.maxRootError > 0.01) issues.push("Moving roots");
      if (this.maxLengthError > 0.055) issues.push("Length drift");
      return {
        issues,
        examples: this.examples,
        samples: this.samples,
        rootSlipPx: px(this.maxRootError),
        maxTravelPx: px(this.maxBend),
        segmentStrain: px(this.maxLengthError),
        panels: this.panels.map((p) => ({ ...p, min: px(p.min), max: px(p.max) })),
      };
    }
  }
  host.StrandMonitor = Monitor;
})(globalThis);
