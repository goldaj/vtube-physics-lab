import test from "node:test";
import assert from "node:assert/strict";
import "../gesture/articulation.js";

const { Player } = globalThis.ArticulatedMotion;
const clip = {
  frames: 5,
  duration: 1000,
  accent: 250,
  hold: 500,
  hands: { R: "open" },
  tracks: {
    "R.arm": [0, 45, 33, 10, 0],
    "R.fore": [0, 130, 120, 23, 0],
    "R.turn": [0, 1, 1, 0.6, 0],
    hips: [0, -2, -1, 2, 0],
  },
};
const profile = {
  channels: [
    "hips",
    "sway",
    "bend",
    "rise",
    "lean",
    "twist",
    ...["R", "L"].flatMap((s) => ["arm", "fore", "turn", "lift"].map((k) => s + "." + k)),
  ],
  clips: { raise: clip, other: { ...clip, hold: 0 } },
};

test("a held cue extends only the sustain, then finishes once despite a short silence", () => {
  const player = new Player(profile),
    events = [];
  assert.ok(player.start("raise", "right", 100, { phrase: true, notify: (s) => events.push(s) }));
  player.tick(100);
  assert.deepEqual(events, []);
  player.tick(350, false);
  assert.equal(player.pose["R.arm"], 45);
  player.tick(900, false);
  assert.equal(player.pose["R.arm"], 33);
  for (const ms of [1250, 2200, 3870, 6760]) {
    player.tick(ms, true);
    player.tick(ms + 160, false);
    assert.equal(player.pose["R.arm"], 33);
  }
  assert.ok(player.start("keep", "auto", 6990));
  player.tick(7300, false);
  assert.equal(player.pose["R.arm"], 33);
  player.tick(8110, false);
  player.tick(9500);
  assert.deepEqual(events, ["started", "confirmed"]);
  assert.ok(Object.values(player.pose).every((v) => v === 0));
  assert.ok(!player.start("keep", "left", 9600));
});

test("interruption blends from the last displayed limbs and never confirms the old action", () => {
  const p = new Player(profile),
    old = [],
    next = [];
  p.start("raise", "right", 0, { notify: (s) => old.push(s) });
  p.tick(250, true);
  const mid = { ...p.pose };
  p.start("other", "left", 250, { notify: (s) => next.push(s) });
  p.tick(250, true);
  assert.deepEqual(p.pose, mid);
  p.tick(750, true);
  assert.equal(p.pose["R.arm"], 0);
  assert.equal(p.pose["L.arm"], 33);
  assert.equal(p.pose.hips, 1);
  assert.equal(p.hands.L, "open");
  p.stop(755);
  p.tick(800);
  assert.ok(p.pose["L.arm"] > 0);
  assert.ok(!p.tick(1120));
  assert.deepEqual(old, ["started", "interrupted"]);
  assert.deepEqual(next, ["started", "interrupted"]);
  p.stop(1170, true);
  assert.deepEqual(p.inertia, [0, 0]);
});

test("unknown, expired, malformed and simple choices fail independently of playback", () => {
  const p = new Player(profile),
    events = [];
  assert.ok(!p.start("constructor", "auto", 0));
  assert.ok(!p.start("raise", "east", 0));
  assert.ok(p.start("other", "auto", 20, { mirror: true, notify: (s) => events.push(s) }));
  assert.ok(!p.start("keep", "auto", 25));
  p.tick(1510, true);
  assert.deepEqual(events, ["unavailable"]);
  assert.equal(p.run, null);
  assert.ok(!p.tick(1700, true));
});

test("cropping and inertia operate on pose changes and return to rest", () => {
  const p = new Player(profile);
  p.start("raise", "auto", 0, { mirror: true });
  p.tick(0, false, true);
  p.tick(250, false, true);
  assert.ok(p.pose["L.arm"] < 45);
  p.tick(280, false, false);
  assert.ok(p.crop > 0 && p.crop < 1);
  assert.ok(p.inertia.some((v) => Math.abs(v) > 0));
  for (let t = 310; t <= 3000; t += 30) p.tick(t);
  assert.deepEqual(p.inertia, [0, 0]);
  assert.ok(Object.values(p.pose).every((v) => v === 0));
});

test("the moving sleeve trails its own forearm and clears on skips and hard resets", () => {
  for (const [side, active] of [["right", 0], ["left", 1]]) {
    const p = new Player(profile);
    p.start("raise", side, 0);
    p.tick(0);
    p.tick(60);
    const rise = p.sleeve[active];
    assert.ok(rise > 0 && rise < 1);
    assert.equal(p.sleeve[1 - active], 0);
    p.tick(130);
    assert.ok(p.sleeve[active] > rise);
    p.tick(350);
    assert.deepEqual(p.sleeve, [0, 0]);
    p.tick(440);
    assert.ok(p.sleeve[active] < 0);
    p.stop(440, true);
    assert.deepEqual(p.sleeve, [0, 0]);
  }
});

test("tight framing keeps the hand close to its drawn angle on both sides", () => {
  const withWrists = { ...profile, channels: [...profile.channels, "L.wrist", "R.wrist"] };
  for (const [side, key, other] of [
    ["right", "R", "L"],
    ["left", "L", "R"],
  ]) {
    const p = new Player(withWrists);
    p.start("raise", side, 0);
    p.tick(250, false, true);
    assert.ok(p.pose[key + ".fore"] > 130);
    assert.ok(p.pose[key + ".wrist"] < 0);
    assert.ok(Math.abs(p.pose[key + ".fore"] + p.pose[key + ".wrist"] - 130) < 4);
    assert.equal(p.pose[other + ".wrist"], 0);
    p.stop(300, true);
    assert.ok(Object.values(p.pose).every((v) => v === 0));
  }
});

test("hand landmarks follow mirrored triangles and reject points outside their cell", async () => {
  await import("../gesture/sweep.js");
  const vertices = new Float32Array([0, 0, 1, 0, 0, 1]);
  const core = {
    getModel: () => ({ drawables: { ids: ["palm"] } }),
    getDrawableVertices: () => vertices,
    getDrawableVertexUvs: () => [0, 0, 1, 0, 0, 1],
    getDrawableVertexIndices: () => [0, 1, 2],
  };
  const probe = MotionValidator.instrument(
    core,
    {},
    {
      canvas: [400, 400, 200, 200, 100],
      atlas: [100, 100],
      arms: [],
      prefix: "",
    }
  );
  assert.deepEqual(probe.landmark(0, 30, 80), [230, 180]);
  vertices[2] = -1;
  assert.deepEqual(probe.landmark(0, 30, 80), [170, 180]);
  assert.throws(() => probe.landmark(0, 90, 10), /Off-mesh/);
});
