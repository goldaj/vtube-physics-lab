// Compare the actual deliverable readers, including topology and every posed vertex.
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { readFileSync } from "node:fs";
import "../strands.js";

const { data, sources } = JSON.parse(readFileSync(0, "utf8"));
const rig = new StrandMotion.Rig(data);
const src = sources.map((a) => Float32Array.from(a));
let time = 0;
const frames = Array.from({ length: 180 }, (_, i) => {
  time += i === 139 ? 400 : [8, 16, 24, 33, 42, 60, 15][i % 7];
  const a = i / 18;
  return [
    time,
    i !== 83,
    1.3 * Math.sin(a * 7),
    0.72 * Math.cos(a * 3),
    Math.cos(a * 5),
    Math.sin(a),
    0.4 * Math.cos(a * 2),
  ];
});
const output = spawnSync("java", ["-cp", process.argv[2], "HairParity"], {
  input: JSON.stringify({ data, sources, frames }),
  maxBuffer:
    1024 +
    rig.panels.reduce(
      (n, p) => n + 12 + p.uv.byteLength * (1 + frames.length) + p.indices.byteLength,
      0,
    ),
});
if (output.error) throw output.error;
if (output.status !== 0) throw new Error(output.stderr.toString("utf8").slice(0, 800));
const raw = output.stdout;
let pos = 0,
  coords = 0,
  maxErrorPx = 0;
for (const p of rig.panels) {
  assert.equal(raw.readInt32BE(pos), p.count);
  pos += 4;
  assert.equal(raw.readInt32BE(pos), p.uv.length);
  pos += 4;
  for (const v of p.uv) {
    assert.equal(raw.readFloatBE(pos), v);
    pos += 4;
  }
  assert.equal(raw.readInt32BE(pos), p.indices.length);
  pos += 4;
  for (const i of p.indices) {
    assert.equal(raw.readUInt16BE(pos), i);
    pos += 2;
  }
}
for (const f of frames) {
  rig.step(...f);
  assert.equal(raw[pos++], Number(rig.last !== null));
  if (!f[1]) continue;
  rig.panels.forEach((p, i) => {
    for (const x of p.pose(src[i], rig.unit)) {
      maxErrorPx = Math.max(maxErrorPx, Math.abs(raw.readFloatBE(pos) - x) * data.ppu);
      pos += 4;
      coords++;
    }
  });
}
assert.equal(pos, raw.length);
assert.ok(maxErrorPx < 0.001, "Java/JS divergence: " + maxErrorPx + " px");
console.log(JSON.stringify({ frames: frames.length, coords, maxErrorPx }));
