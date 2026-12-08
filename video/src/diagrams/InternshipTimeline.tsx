import React from "react";
import {C, FONT} from "../theme";
import {Board, Canvas, Txt, useP} from "../kit/diagram";

export const ITL = {w: 1600, h: 580};

const X0 = 150;
const X1 = 1390;
const DAYS = 112; // 20 Aug to 10 Dec 2026
const x = (d: number) => X0 + (d / DAYS) * (X1 - X0);
const Y = 220;

const PHASES: {from: number; to: number; label: string; row: 0 | 1 | 2; tone: string}[] = [
  {from: 0, to: 13, label: "Orientation, domain study, literature", row: 0, tone: C.blueWash},
  {from: 14, to: 41, label: "OULAD audit, point-in-time features", row: 1, tone: C.blueWash},
  {from: 42, to: 55, label: "144 experiments, prototype", row: 0, tone: C.blueWash},
  {from: 56, to: 62, label: "Review 1", row: 2, tone: C.yellowWash},
  {from: 63, to: 93, label: "Audit and corrected design", row: 1, tone: C.blueWash},
  {from: 94, to: 109, label: "Build, evaluate, write", row: 0, tone: C.greenWash},
];

// The internship as a railway line: twelve certified weeks, then the run-up to Review 2.
export const InternshipTimeline: React.FC<{bg?: string}> = ({bg}) => {
  const track = useP(0, 24);
  const after = useP(60, 16);
  const end = X0 + (X1 - X0) * track;
  return (
    <Canvas w={ITL.w} h={ITL.h} bg={bg}>
      <g opacity={after}>
        <rect x={x(93)} y={30} width={x(112) - x(93)} height={525} fill={C.ruleSoft} />
        <text x={(x(93) + x(112)) / 2} y={545} fontFamily={FONT} fontSize={19} fill={C.ink3} textAnchor="middle">after the internship period</text>
      </g>
      {Array.from({length: Math.floor((end - X0) / 16)}, (_, i) => (
        <line key={i} x1={X0 + i * 16} y1={Y - 10} x2={X0 + i * 16} y2={Y + 10} stroke={C.ink3} strokeWidth={3} />
      ))}
      <line x1={X0} y1={Y - 5} x2={end} y2={Y - 5} stroke={C.ink} strokeWidth={3} />
      <line x1={X0} y1={Y + 5} x2={end} y2={Y + 5} stroke={C.ink} strokeWidth={3} />
      {Array.from({length: 13}, (_, w) => w * 7).map((d, i) => (
        <g key={d} opacity={useP(10 + i, 8)}>
          <line x1={x(d)} y1={Y + 14} x2={x(d)} y2={Y + 24} stroke={C.ink3} strokeWidth={2} />
          {i % 2 === 0 && i < 12 ? <text x={x(d + 3.5)} y={Y + 44} fontFamily={FONT} fontSize={17} fill={C.ink3} textAnchor="middle">week {i + 1}</text> : null}
        </g>
      ))}
      {[{d: 0, t: "Start · 20 Aug", tone: "yellow" as const}, {d: 57, t: "Review 1 · 16 Oct", tone: "yellow" as const},
        {d: 93, t: "Ends · 21 Nov", tone: "ink" as const}, {d: 112, t: "Review 2 · 10 Dec", tone: "blue" as const, high: true}].map((s: {d: number; t: string; tone: "yellow" | "ink" | "blue"; high?: boolean}, i) => (
        <g key={s.t}>
          <line x1={x(s.d)} y1={s.high ? Y - 124 : Y - 74} x2={x(s.d)} y2={Y - 14} stroke={C.ink} strokeWidth={2.5} opacity={useP(18 + i * 8, 10)} />
          <circle cx={x(s.d)} cy={Y} r={12} fill={s.tone === "yellow" ? C.yellow : s.tone === "blue" ? C.blue : C.ink}
            stroke={C.ink} strokeWidth={3} opacity={useP(18 + i * 8, 10)} />
          <Board x={x(s.d)} y={s.high ? Y - 174 : Y - 124} text={s.t} size={24} start={18 + i * 8} tone={s.tone} anchor="middle" />
        </g>
      ))}
      {PHASES.map((p, i) => {
        const y0 = 290 + p.row * 76;
        const o = useP(34 + i * 6, 12);
        return (
          <g key={p.label} opacity={o}>
            <rect x={x(p.from)} y={y0} width={Math.max(x(p.to + 1) - x(p.from) - 4, 8)} height={26} rx={4} fill={p.tone}
              stroke={p.tone === C.yellowWash ? C.yellowEdge : p.tone === C.greenWash ? C.green : C.blue} strokeWidth={2} />
            <text x={x(p.from)} y={y0 + 54} fontFamily={FONT} fontSize={21} fontWeight={600} fill={C.ink}>{p.label}</text>
          </g>
        );
      })}
      <Txt x={X0} y={26} size={20} color={C.ink3} start={4}>Certified internship: 20 August to 21 November 2026 (Boston Training Academy)</Txt>
    </Canvas>
  );
};
