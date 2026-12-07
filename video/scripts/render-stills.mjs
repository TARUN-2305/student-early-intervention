// Render every diagram composition to PNG (2x, for Word and slides) and vector PDF (for LaTeX).
// Usage: node scripts/render-stills.mjs [id-filter]
import path from "node:path";
import fs from "node:fs";
import {bundle} from "@remotion/bundler";
import {getCompositions, renderStill} from "@remotion/renderer";

const root = path.resolve(import.meta.dirname, "..");
const outDir = path.resolve(root, "..", "artifacts", "review2", "figures", "diagrams");
fs.mkdirSync(outDir, {recursive: true});
const filter = process.argv[2] ?? "fig-";
const serveUrl = await bundle({entryPoint: path.join(root, "src", "index.ts")});
const comps = (await getCompositions(serveUrl)).filter((c) => c.id.startsWith("fig-") && c.id.includes(filter));
for (const c of comps) {
  for (const fmt of ["png", "pdf"]) {
    const output = path.join(outDir, `${c.id}.${fmt}`);
    await renderStill({composition: c, serveUrl, output, imageFormat: fmt, scale: fmt === "png" ? 2 : 1, overwrite: true});
  }
  console.log("rendered", c.id, `${c.width}x${c.height}`);
}
