import test from "node:test";
import assert from "node:assert/strict";
import "../hair/strands.js";
import { run } from "../hair/stress.mjs";

// A small head ribbon, a lighter wisp, and a side-dependent rest correction.
function project() {
  const sources = [[-0.2, 0.4, 0.2, 0.4, -0.2, -0.4, 0.2, -0.4]];
  const panel = {
    name: "side",
    count: 4,
    bind: [],
    turn: [],
    weights: [],
    indices: [0, 2, 1, 1, 2, 3],
    uv: [],
    grid: [0, 2, 2],
    probes: [
      { id: "mass", kind: "guide", root: 0, tip: 2 },
      { id: "loose", kind: "free", root: 5, tip: 11, stride: 3 },
    ],
  };
  const add = (x, y, k, m, t) => {
    panel.bind.push(0, 1, 2, x, y);
    panel.uv.push(x, 1 - y);
    panel.turn.push(-5, 12);
    panel.weights.push(k, m, t, 0, 0, 0);
  };
  for (let i = 0; i < 4; i++) add(i % 2, i >> 1, 0, 0, i >> 1);
  for (let i = 0; i < 9; i++) {
    const h = Math.floor(i / 3) / 2;
    add(0.5 + ((i % 3) - 1) * 0.056, h, 1, (1 - h) / 120, h / 120);
    if (i >= 3 && i % 3) {
      const n = i + 4;
      panel.indices.push(n - 4, n - 1, n - 3, n - 3, n - 1, n);
    }
  }
  const data = {
    format: "hair-v1",
    prefix: "test_",
    response: [
      [2, 0.7, 36, 14, 0.1],
      [2.72, 0.5, 34, 8, -0.4],
    ],
    ppu: 250,
    panels: [panel],
  };
  return { data, sources };
}
test("a reused moving head cannot drag the roots off their posed parent", () => {
  const { data, sources } = project(),
    sig = structuredClone(sources);
  const rig = new StrandMotion.Rig(data),
    p = rig.panels[0];
  rig.step(0, true, 0, 0, 0);
  rig.step(41, true, 0.7, 0.1, 0.1, 1, 0);
  const frame = p.pose(sources[0], rig.unit);
  assert.ok(Math.abs(frame[0] - (-0.2 + 12 * rig.unit)) < 1e-6);
  assert.equal(frame[5 * 2], p.base[5 * 2]);
  assert.notEqual(frame[11 * 2], p.base[11 * 2]);
  const offset = sources[0].map((x, i) => x + (i % 2 ? 0.13 : -0.09));
  const reference = frame.slice(),
    moved = p.pose(offset, rig.unit);
  assert.equal(frame, moved, "reuse the render buffer");
  for (let i = 0; i < frame.length; i++)
    assert.ok(Math.abs(moved[i] - reference[i] - (i % 2 ? 0.13 : -0.09)) < 1e-6);
  assert.deepEqual(sources, sig);
});
test("30/60/120 Hz agree on a linear ramp and a direction reversal", () => {
  const sample = (fps) => {
    const { data } = project(),
      rig = new StrandMotion.Rig(data);
    for (let i = 0; i <= fps; i++)
      rig.step((i * 1000) / fps, true, 1 - Math.abs(1 - (2 * i) / fps), -i / fps, 0.14);
    return rig.strands.map((s) => s.tx);
  };
  const a = sample(120);
  for (const fps of [30, 60]) sample(fps).forEach((v, i) => assert.ok(Math.abs(a[i] - v) < 1e-8));
});
test("leaving, losing time, or resuming never replays a previous impulse", () => {
  const { data } = project(),
    rig = new StrandMotion.Rig(data);
  const checkRest = () => assert.ok(rig.strands.every((s) => s.tx === 0 && s.ty === 0));
  rig.step(0, true, 1, 0, 0);
  rig.step(50, true, 0, 0, 0);
  const hold = rig.strands[0].tx;
  rig.step(50, true, 0, 0, 0);
  assert.equal(rig.strands[0].tx, hold);
  rig.step(501, true, 0.2, 0, 0);
  checkRest();
  rig.step(581, true, 1, 0, 0);
  rig.step(608, false);
  rig.step(610, true, -0.4, 0.3, 0);
  checkRest();
  rig.step(1, true, 0.5, 0.5, 0);
  checkRest();
});
test("sharp accelerations keep the free strip oriented and return it to rest", () => {
  const { metrics, trace } = run(project(), 60, true);
  assert.deepEqual(metrics.issues, []);
  assert.equal(metrics.rootSlipPx, 0);
  assert.ok(metrics.maxTravelPx > 10 && metrics.residualPx < 0.01);
  assert.equal(trace.frames.length, 481);
  assert.equal(trace.pointIds[3], "loose.tip");
});
test("the inactive layout and original methods survive a style switch and disposal", () => {
  const { data, sources } = project();
  const core = {
    getModel: () => ({
      canvasinfo: { PixelsPerUnit: 250 },
      drawables: { ids: ["test_side", "other"] },
    }),
    getDrawableVertexCount: (i) => (i ? 8 : 4),
    getDrawableVertices: () => sources[0],
    getDrawableVertexUvs: () => [],
    getDrawableVertexIndices: () => [],
    getDrawableVertexIndexCount: () => 0,
  };
  const old = { ...core },
    view = StrandMotion.attach(core, data);
  assert.equal(core.getDrawableVertexCount(0), 4);
  view.rig.step(85, true, 0.2, 0.1, 0.05);
  assert.equal(core.getDrawableVertexCount(0), 13);
  assert.equal(core.getDrawableVertexCount(1), 8);
  assert.equal(core.getDrawableVertexIndices(0).length, 30);
  assert.equal(core.getDrawableVertices(0).length, 26);
  view.rig.step(130, false);
  assert.equal(core.getDrawableVertices(0), sources[0]);
  view.destroy();
  assert.deepEqual(core, old);
  assert.throws(() => StrandMotion.attach(core, { ...data, ppu: 123 }));
  assert.deepEqual(core, old);
});
test("reject malformed inputs before rendering", () => {
  for (const bad of [
    (d) => (d.panels[0].indices[1] = 100),
    (d) => (d.panels[0].weights[0] = 23),
    (d) => (d.panels[0].bind[0] = 4),
    (d) => (d.panels[0].probes[1].tip = 16),
    (d) => (d.panels[0].grid[0] = 0.1),
    (d) => Object.assign(d.panels[0].probes[1], { root: 5.2, tip: 11.2 }),
    (d) => d.panels[0].turn.pop(),
    (d) => (d.response[1][0] = NaN),
  ]) {
    const { data } = project();
    bad(data);
    assert.throws(() => new StrandMotion.Rig(data));
  }
});
test("one driver may move several panels without merging their trace markers", () => {
  const { data, sources } = project();
  data.panels.push({ ...data.panels[0], name: "second" });
  const monitor = new StrandMonitor(new StrandMotion.Rig(data), data);
  assert.equal(new Set(monitor.trace.pointIds).size, 8);
  assert.equal(monitor.trace.pointIds[4], "mass#2.root");
});
