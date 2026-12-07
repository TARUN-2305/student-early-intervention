import {continueRender, delayRender, staticFile} from "remotion";

// Fonts are bundled files (OFL): Anek Latin (the app's typeface, variable weight and width) and IBM Plex Mono.
const handle = delayRender("Loading fonts");

const faces = [
  new FontFace("Anek", `url(${staticFile("fonts/anek-latin-wdth.woff2")}) format('woff2')`, {
    weight: "100 800",
    stretch: "75% 125%",
  }),
  new FontFace("Plex Mono", `url(${staticFile("fonts/ibm-plex-mono-latin-400-normal.woff2")}) format('woff2')`, {
    weight: "400",
  }),
  new FontFace("Plex Mono", `url(${staticFile("fonts/ibm-plex-mono-latin-500-normal.woff2")}) format('woff2')`, {
    weight: "500",
  }),
];

Promise.all(faces.map((f) => f.load()))
  .then((loaded) => {
    loaded.forEach((f) => (document.fonts as unknown as {add: (x: FontFace) => void}).add(f));
    continueRender(handle);
  })
  .catch((err) => {
    console.error("font load failed", err);
    continueRender(handle);
  });
