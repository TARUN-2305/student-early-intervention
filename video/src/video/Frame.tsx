import React from "react";
import {AbsoluteFill, Easing, interpolate, useCurrentFrame} from "remotion";
import {C, FONT} from "../theme";
import timeline from "../timeline.json";

type Cue = {text: string; from: number; to: number};
type Scene = {id: string; section: string; from: number; dur: number; audioFrom: number; audioSeconds: number; cues: Cue[]};
export const TL = timeline as {fps: number; total: number; scenes: Scene[]};

export const CONTENT = {x: 60, y: 96, w: 1800, h: 840};
const RAIL_Y = 1046;
const RX0 = 170;
const RX1 = 1750;

const sections = (() => {
  const out: {name: string; from: number}[] = [];
  for (const s of TL.scenes) {
    if (s.section === "Start") continue;
    if (!out.length || out[out.length - 1].name !== s.section) out.push({name: s.section, from: s.from});
  }
  return out;
})();

const railX = (frame: number) => RX0 + (frame / TL.total) * (RX1 - RX0);

// Header board, burned-in caption and the course-as-railway progress line, drawn over every scene.
export const Chrome: React.FC = () => {
  const frame = useCurrentFrame();
  const scene = TL.scenes.find((s) => frame >= s.from && frame < s.from + s.dur) ?? TL.scenes[TL.scenes.length - 1];
  const local = frame - scene.from;
  const cue = scene.cues.find((c) => local >= c.from && local < c.to + 6);
  const cueOpacity = cue ? interpolate(local, [cue.from, cue.from + 6, cue.to, cue.to + 6], [0, 1, 1, 0],
    {extrapolateLeft: "clamp", extrapolateRight: "clamp"}) : 0;
  const boardIn = interpolate(local, [0, 12], [0, 1], {extrapolateRight: "clamp", easing: Easing.out(Easing.cubic)});
  const label = scene.section === "Start" ? "Summer internship · Review 2" : scene.section;
  return (
    <AbsoluteFill style={{pointerEvents: "none"}}>
      {/* header */}
      <div style={{position: "absolute", left: 60, top: 22, opacity: scene.section === "Start" ? 0 : boardIn, transform: `translateX(${(1 - boardIn) * -20}px)`,
        background: C.yellow, border: `3px solid ${C.ink}`, borderRadius: 3, padding: "4px 18px", fontFamily: FONT,
        fontWeight: 800, fontSize: 26, letterSpacing: "0.05em", fontVariationSettings: "'wdth' 78", color: C.ink,
        textTransform: "uppercase"}}>{label}</div>
      <div style={{position: "absolute", right: 60, top: 30, fontFamily: FONT, fontSize: 22, color: C.ink3}}>
        Early-warning and check-in · Tarun R, RVCE
      </div>
      <div style={{position: "absolute", left: 60, right: 60, top: 80, height: 2, background: C.rule}} />

      {/* caption */}
      {cue ? (
        <div style={{position: "absolute", left: 0, right: 0, top: 952, display: "flex", justifyContent: "center", opacity: cueOpacity}}>
          <div style={{background: "rgba(22,24,29,0.88)", color: "#fff", fontFamily: FONT, fontSize: 29, lineHeight: 1.25,
            padding: "8px 22px", borderRadius: 8, maxWidth: 1500, textAlign: "center"}}>{cue.text}</div>
        </div>
      ) : null}

      {/* progress rail */}
      <svg width={1920} height={1080} style={{position: "absolute", left: 0, top: 0}}>
        {Array.from({length: Math.floor((RX1 - RX0) / 14)}, (_, i) => (
          <line key={i} x1={RX0 + i * 14} y1={RAIL_Y - 6} x2={RX0 + i * 14} y2={RAIL_Y + 6} stroke={C.board} strokeWidth={2} />
        ))}
        <line x1={RX0} y1={RAIL_Y - 3} x2={RX1} y2={RAIL_Y - 3} stroke={C.ink3} strokeWidth={1.5} />
        <line x1={RX0} y1={RAIL_Y + 3} x2={RX1} y2={RAIL_Y + 3} stroke={C.ink3} strokeWidth={1.5} />
        <line x1={RX0} y1={RAIL_Y} x2={railX(frame)} y2={RAIL_Y} stroke={C.blue} strokeWidth={6} />
        {sections.map((s) => {
          const x = railX(s.from);
          const passed = frame >= s.from;
          return (
            <g key={s.name}>
              <circle cx={x} cy={RAIL_Y} r={7} fill={passed ? C.blue : C.surface} stroke={C.ink} strokeWidth={2} />
              <text x={x} y={RAIL_Y - 14} fontFamily={FONT} fontSize={15} fontWeight={passed ? 700 : 500}
                fill={passed ? C.ink : C.ink3} textAnchor="middle">{s.name}</text>
            </g>
          );
        })}
        <g transform={`translate(${railX(frame)} ${RAIL_Y - 9})`}>
          <rect x={-15} y={0} width={30} height={18} rx={3} fill={C.yellow} stroke={C.ink} strokeWidth={2} />
        </g>
      </svg>
    </AbsoluteFill>
  );
};
