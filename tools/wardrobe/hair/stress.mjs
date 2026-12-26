// Offline stress pass over a neutral binding. Runtime character QA is separate.
import { readFileSync, writeFileSync } from "node:fs";
import { pathToFileURL } from "node:url";
import "./strands.js";
import "./monitor.js";

export function run({ data, sources }, fps = 60, save = false) {
  if (!(fps >= 15 && fps <= 240 && Number.isInteger(fps))) throw Error("Invalid frame rate");
  const solver = new StrandMotion.Rig(data),
    monitor = new StrandMonitor(solver, data);
  const vectors = sources.map((p) => Float32Array.from(p));
  for (let i = 0; i <= fps * 8; i++) {
    const t = i / fps,
      f = t < 0.3 || t > 5 ? 0 : 1;
    const x = f * (1.5 * Math.sin(10 * t) + 0.64 * Math.cos(21.3 * t)),
      y = f * 0.68 * Math.sin(7.5 * t);
    const turn = f * Math.sin(5.2 * t);
    solver.step(t * 1000, true, x, y, y * 0.86, turn);
    monitor.sample(t * 1000, vectors, save);
  }
  const metrics = monitor.summary(),
    residual = Math.max(...solver.strands.map((s) => Math.hypot(s.tx, s.ty)));
  return {
    metrics: { ...metrics, fps, residualPx: +residual.toFixed(5) },
    trace: save ? monitor.trace : null,
  };
}
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const [fps, tracePath] = process.argv.slice(2);
  const { metrics, trace } = run(JSON.parse(readFileSync(0, "utf8")), Number(fps), !!tracePath);
  if (tracePath) writeFileSync(tracePath, JSON.stringify(trace));
  console.log(JSON.stringify(metrics));
  if (metrics.issues.length) process.exitCode = 1;
}
