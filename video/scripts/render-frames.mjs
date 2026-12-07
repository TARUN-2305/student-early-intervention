// Render chosen frames of the Demo composition as PNGs for visual checks.
// Usage: node scripts/render-frames.mjs <fraction-in-scene> [sceneIds...]
import path from "node:path";
import fs from "node:fs";
import {bundle} from "@remotion/bundler";
import {renderStill, selectComposition} from "@remotion/renderer";

const root = path.resolve(import.meta.dirname, "..");
const tl = JSON.parse(fs.readFileSync(path.join(root, "src", "timeline.json"), "utf-8"));
const frac = Number(process.argv[2] ?? 0.6);
const only = process.argv.slice(3);
const out = path.join(root, "out", "frames");
fs.mkdirSync(out, {recursive: true});
const serveUrl = await bundle({entryPoint: path.join(root, "src", "index.ts")});
const composition = await selectComposition({serveUrl, id: "Demo"});
for (const s of tl.scenes) {
  if (only.length && !only.includes(s.id)) continue;
  const frame = s.from + Math.round(s.dur * frac);
  await renderStill({composition, serveUrl, frame, output: path.join(out, `${s.id}-${Math.round(frac * 100)}.png`), scale: 0.5, overwrite: true});
  console.log("frame", s.id, frame);
}
