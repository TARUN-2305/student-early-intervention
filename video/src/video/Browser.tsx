import React from "react";
import {Easing, Img, interpolate, staticFile, useCurrentFrame} from "remotion";
import {C, FONT, MONO} from "../theme";

// A screenshot shown inside a browser window, with a slow camera (zoom and pan) and yellow highlight boxes.
// Coordinates for focus points and boxes are fractions of the screenshot (0..1).
export type Shot = {
  src: string;                    // file in public/shots
  from: number;                   // frame within the scene
  to: number;
  aspect?: number;                // height / width of the image; default 1800/2880
  url?: string;
  cam?: {s: number; fx: number; fy: number}[]; // camera keys spread evenly over the shot
  boxes?: {x: number; y: number; w: number; h: number; at: number; label?: string}[]; // at: fraction of shot
  label?: string;                 // station-board tag above the window
};

export const WIN = {x: 285, y: 112, w: 1350, h: 800};
const BAR = 38;

const ease = Easing.bezier(0.45, 0, 0.25, 1);

const ShotView: React.FC<{shot: Shot}> = ({shot}) => {
  const frame = useCurrentFrame();
  const len = shot.to - shot.from;
  const t = Math.min(Math.max((frame - shot.from) / Math.max(len, 1), 0), 1);
  const keys = shot.cam ?? [{s: 1, fx: 0.5, fy: 0}];
  const seg = keys.length > 1 ? Math.min(Math.floor(t * (keys.length - 1)), keys.length - 2) : 0;
  const lt = keys.length > 1 ? ease(t * (keys.length - 1) - seg) : 0;
  const a = keys[seg];
  const b = keys[Math.min(seg + 1, keys.length - 1)];
  const s = a.s + (b.s - a.s) * lt;
  const fx = a.fx + (b.fx - a.fx) * lt;
  const fy = a.fy + (b.fy - a.fy) * lt;
  const vw = WIN.w;
  const vh = WIN.h - BAR;
  const iw = vw * s;
  const ih = iw * (shot.aspect ?? 1800 / 2880);
  const ox = Math.min(0, Math.max(vw - iw, vw / 2 - fx * iw));
  const oy = Math.min(0, Math.max(vh - ih, vh / 2 - fy * ih));
  const fade = interpolate(frame, [shot.from, shot.from + 10, shot.to - 10, shot.to], [0, 1, 1, 0],
    {extrapolateLeft: "clamp", extrapolateRight: "clamp"});
  return (
    <div style={{position: "absolute", left: 0, top: BAR, width: vw, height: vh, overflow: "hidden", opacity: fade}}>
      <Img src={staticFile(`shots/${shot.src}`)} style={{position: "absolute", left: ox, top: oy, width: iw, height: ih}} />
      {(shot.boxes ?? []).map((bx, i) => {
        const p = interpolate(t, [bx.at, bx.at + 0.06], [0, 1], {extrapolateLeft: "clamp", extrapolateRight: "clamp"});
        return (
          <div key={i} style={{position: "absolute", left: ox + bx.x * iw - 6, top: oy + bx.y * ih - 6,
            width: bx.w * iw + 12, height: bx.h * ih + 12, border: `5px solid ${C.yellow}`, borderRadius: 10,
            boxShadow: "0 0 0 3px rgba(22,24,29,0.85)", opacity: p, transform: `scale(${1.04 - 0.04 * p})`}}>
            {bx.label ? (
              <div style={{position: "absolute", left: -5, top: -44, background: C.yellow, border: `3px solid ${C.ink}`,
                padding: "2px 12px", fontFamily: FONT, fontWeight: 800, fontSize: 22, letterSpacing: "0.04em",
                fontVariationSettings: "'wdth' 80", color: C.ink, whiteSpace: "nowrap", textTransform: "uppercase"}}>{bx.label}</div>
            ) : null}
          </div>
        );
      })}
    </div>
  );
};

export const Browser: React.FC<{shots: Shot[]}> = ({shots}) => {
  const frame = useCurrentFrame();
  const current = shots.find((s) => frame >= s.from && frame < s.to) ?? shots[shots.length - 1];
  const appear = interpolate(frame, [0, 14], [0, 1], {extrapolateRight: "clamp", easing: Easing.out(Easing.cubic)});
  return (
    <div style={{position: "absolute", left: WIN.x, top: WIN.y, width: WIN.w, height: WIN.h, borderRadius: 12,
      overflow: "hidden", background: C.surface, boxShadow: "0 18px 50px rgba(22,24,29,0.22), 0 0 0 1px rgba(22,24,29,0.12)",
      opacity: appear, transform: `translateY(${(1 - appear) * 24}px)`}}>
      <div style={{height: BAR, background: "#e9eae4", display: "flex", alignItems: "center", gap: 8, padding: "0 16px"}}>
        {["#c8102e", "#f5c518", "#2f6b3f"].map((c) => <div key={c} style={{width: 12, height: 12, borderRadius: 6, background: c, opacity: 0.8}} />)}
        <div style={{marginLeft: 18, background: C.surface, borderRadius: 6, padding: "3px 14px", fontFamily: MONO, fontSize: 16,
          color: C.ink2, minWidth: 520}}>{current.url ?? "localhost:8000"}</div>
        {current.label ? (
          <div style={{marginLeft: "auto", fontFamily: FONT, fontWeight: 800, fontSize: 18, letterSpacing: "0.06em",
            color: C.ink2, textTransform: "uppercase"}}>{current.label}</div>
        ) : null}
      </div>
      {shots.map((s) => (frame >= s.from - 2 && frame < s.to + 2 ? <ShotView key={s.src + s.from} shot={s} /> : null))}
    </div>
  );
};
