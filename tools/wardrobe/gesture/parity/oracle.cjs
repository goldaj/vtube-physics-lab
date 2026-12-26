// Sample the shipped JS reader, including the topology exposed to its renderer.
"use strict";
const fs = require("node:fs");
require("../articulation.js");
const [input, file] = process.argv.slice(2);
const { data, sample, events } = JSON.parse(fs.readFileSync(input, "utf8"));
const { geo, prefix } = sample;
const ids = geo.map((x) => prefix + x.n);
const lookup = (key) => (i) => geo[i][key];
for (const item of geo) {
  item.v = new Float32Array(item.v);
  item.uv = new Float32Array(item.uv);
  item.tri = new Uint16Array(item.tri);
}
const order = Int32Array.from(geo, (x) => x.z);
const core = {
  getModel: () => ({ drawables: { ids } }),
  getDrawableVertices: lookup("v"),
  getDrawableVertexUvs: lookup("uv"),
  getDrawableVertexIndices: lookup("tri"),
  getDrawableTextureIndices: lookup("tex"),
  getDrawableVertexIndexCount: (i) => geo[i].tri.length,
  getDrawableVertexCount: (i) => geo[i].v.length / 2,
  getDrawableDynamicFlagIsVisible: (i) => geo[i].o > 0.001,
  getDrawableOpacity: lookup("o"),
  getDrawableRenderOrders: () => order,
};
const rig = ArticulatedMotion.attach(core, data, 2000);
const out = fs.openSync(file, "w");
const block = Buffer.allocUnsafe(262144);
let pos = 0,
  status = [];
function flush() {
  if (pos) fs.writeFileSync(out, block.subarray(0, pos));
  pos = 0;
}
function val(v) {
  if (!Number.isFinite(v)) throw Error("non-finite sample");
  if (pos === block.length) flush();
  block.writeFloatBE(v, pos);
  pos += 4;
}
const stages = ["started", "confirmed", "interrupted", "unavailable"];
for (const e of events) {
  const { at: t, action } = e;
  if (e.alpha) for (const [n, v] of Object.entries(e.alpha)) geo[ids.indexOf(prefix + n)].o = v;
  if (action === "reset" || action === "stop") rig.player.stop(t, action === "reset");
  if (
    action === "start" &&
    !rig.player.start(e.id, e.side, t, { phrase: e.hold, notify: (s) => status.push(s) })
  )
    throw Error("cannot play " + e.id);
  rig.step(t, !!e.voice, !!e.tight);
  const stack = core.getDrawableRenderOrders();
  val(status.length);
  for (const name of status) val(stages.indexOf(name));
  status = [];
  for (const v of rig.player.inertia) val(v);
  for (let i = 0; i < geo.length; i++) {
    val(stack[i]);
    val(+core.getDrawableDynamicFlagIsVisible(i));
    val(core.getDrawableOpacity(i));
    val(core.getDrawableTextureIndices(i));
    if (core.getDrawableOpacity(i) <= 0.001) continue;
    const points = core.getDrawableVertices(i),
      uv = core.getDrawableVertexUvs(i),
      tri = core.getDrawableVertexIndices(i);
    if (
      points.length !== uv.length ||
      points.length !== 2 * core.getDrawableVertexCount(i) ||
      tri.length !== core.getDrawableVertexIndexCount(i) ||
      tri.some((j) => 2 * j >= points.length)
    )
      throw Error("invalid mesh streams " + ids[i]);
    for (const stream of [points, uv, tri]) {
      val(stream.length);
      for (let k = 0; k < stream.length; k++) val(stream[k]);
    }
  }
}
flush();
fs.closeSync(out);
rig.destroy();
