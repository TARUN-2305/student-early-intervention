import React from "react";
import {C, FONT, MONO} from "../theme";
import {Canvas, Edge, Node, Txt, useP} from "../kit/diagram";

export const SEQ = {w: 1600, h: 1000};

const LANES: {x: number; title: string; tone: "paper" | "wash" | "yellow" | "red" | "ink" | "green"}[] = [
  {x: 110, title: "Student UI", tone: "paper"},
  {x: 330, title: "API", tone: "ink"},
  {x: 560, title: "Check-in engine", tone: "yellow"},
  {x: 800, title: "Safety rules", tone: "red"},
  {x: 1040, title: "Local LLM", tone: "ink"},
  {x: 1270, title: "Grounding", tone: "green"},
  {x: 1490, title: "SQLite", tone: "paper"},
];

type Msg = {from: number; to: number; y: number; text: string; ret?: boolean; color?: string};
const MSGS: Msg[] = [
  {from: 0, to: 1, y: 170, text: "POST /answer"},
  {from: 1, to: 2, y: 228, text: "answer(state, text)"},
  {from: 2, to: 3, y: 286, text: "check_rules(text)"},
  {from: 3, to: 2, y: 340, text: "no match", ret: true},
  {from: 2, to: 4, y: 410, text: "safety screen → JSON"},
  {from: 4, to: 2, y: 464, text: "none · possible · clear", ret: true},
  {from: 2, to: 4, y: 534, text: "assess (fixed system prompt)"},
  {from: 4, to: 2, y: 588, text: "summary, quote, level, follow-up?", ret: true},
  {from: 2, to: 5, y: 648, text: "ground_quote(quote, answer)"},
  {from: 5, to: 2, y: 702, text: "verbatim quote or best sentence", ret: true},
  {from: 1, to: 6, y: 830, text: "save turn + assessment"},
  {from: 1, to: 0, y: 900, text: "next question", ret: true},
];

const Lifeline: React.FC<{x: number; start: number}> = ({x, start}) => {
  const p = useP(start, 30);
  return <line x1={x} y1={104} x2={x} y2={104 + (950 - 104) * p} stroke={C.rule} strokeWidth={2} strokeDasharray="6 6" />;
};

export const Sequence: React.FC<{bg?: string}> = ({bg}) => {
  const alt = useP(70, 16);
  return (
    <Canvas w={SEQ.w} h={SEQ.h} bg={bg}>
      {LANES.map((l, i) => (
        <g key={l.title}>
          <Lifeline x={l.x} start={4 + i * 3} />
          <Node x={l.x - 95} y={30} w={190} h={70} title={l.title} tone={l.tone} titleSize={24} start={i * 3} />
        </g>
      ))}
      {/* activation bars */}
      <rect x={320} y={160} width={20} height={750} fill={C.ruleSoft} stroke={C.ink3} strokeWidth={1} opacity={useP(20)} />
      <rect x={550} y={220} width={20} height={560} fill={C.yellowWash} stroke={C.yellowEdge} strokeWidth={1} opacity={useP(26)} />

      {/* safety alternative */}
      <g opacity={alt}>
        <rect x={515} y={258} width={575} height={232} fill="none" stroke={C.red} strokeWidth={2} strokeDasharray="8 6" rx={4} />
        <rect x={515} y={258} width={70} height={30} fill={C.red} />
        <text x={550} y={279} fill="#fff" fontFamily={MONO} fontSize={17} textAnchor="middle">alt</text>
        <rect x={1120} y={290} width={400} height={170} fill={C.redWash} stroke={C.red} strokeWidth={2} rx={6} />
        <text x={1140} y={326} fill={C.red} fontFamily={FONT} fontSize={23} fontWeight={760}>Rule match or screen = 'clear'</text>
        {["stop the check-in at once", "show Tele-MANAS 14416", "pin an urgent note on the", "mentor's chart"].map((t, i) => (
          <text key={t} x={1140} y={362 + i * 26} fill={C.ink2} fontFamily={FONT} fontSize={20}>{t}</text>
        ))}
        <line x1={1090} y1={374} x2={1120} y2={374} stroke={C.red} strokeWidth={2} />
      </g>

      {MSGS.map((m, i) => {
        const x1 = LANES[m.from].x + (m.to > m.from ? 10 : -10);
        const x2 = LANES[m.to].x + (m.to > m.from ? -10 : 10);
        const mid = (x1 + x2) / 2;
        return (
          <Edge key={i} pts={[[x1, m.y], [x2, m.y]]} start={30 + i * 9} dur={10} dashed={m.ret}
            color={m.ret ? C.ink3 : C.ink} width={m.ret ? 2 : 2.5}
            label={m.text} at={[mid, m.y - 10]} labelSize={19} labelColor={m.ret ? C.ink3 : C.ink} />
        );
      })}
      <Txt x={220} y={140} size={17} anchor="middle" color={C.ink3} start={30}>typed, or a reviewed transcript</Txt>
      {/* self call */}
      <Edge pts={[[570, 742], [650, 742], [650, 784], [572, 784]]} start={140} dur={12} />
      <Txt x={662} y={770} size={19} color={C.ink} start={146}>follow-up (≤ 1 per area) or next area</Txt>
    </Canvas>
  );
};
