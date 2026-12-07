import React from "react";
import {C, FONT} from "../theme";
import {Board, Canvas, useP} from "../kit/diagram";

export const VENN = {w: 1500, h: 1190};

const R = 330;
const A = {x: 540, y: 430};
const B = {x: 960, y: 430};
const Cc = {x: 750, y: 770};

type Item = {lines: string[]; x: number; y: number; start: number; color?: string; italic?: boolean};

const ITEMS: Item[] = [
  // early-warning prediction only
  {lines: ["Course Signals", "Arnold & Pistilli, 2012"], x: 390, y: 290, start: 30},
  {lines: ["OU Analyse", "Herodotou et al., 2019, 2020"], x: 380, y: 380, start: 34},
  {lines: ["Ouroboros", "Hlosta et al., 2017"], x: 385, y: 470, start: 38},
  {lines: ["OULAD", "Kuzilek et al., 2017"], x: 400, y: 560, start: 42},
  // explanation, fairness, trust only
  {lines: ["SHAP", "Lundberg & Lee, 2017"], x: 1110, y: 250, start: 46},
  {lines: ["Counterfactuals", "Wachter et al., 2018"], x: 1120, y: 330, start: 50},
  {lines: ["Calibration", "Guo et al., 2017"], x: 1125, y: 410, start: 54},
  {lines: ["ABROCA slicing", "Gardner et al., 2019"], x: 1120, y: 490, start: 58},
  {lines: ["Algorithmic bias", "Baker & Hawn, 2022"], x: 1105, y: 570, start: 60},
  // prediction ∩ explanation
  {lines: ["Explainers disagree", "Swamy et al., 2022"], x: 750, y: 300, start: 62},
  {lines: ["Protected attributes", "Yu, Lee & Kizilcec, 2021"], x: 750, y: 380, start: 66},
  // conversation only
  {lines: ["LLM self-report chatbots", "Wei et al., 2024"], x: 750, y: 860, start: 70},
  {lines: ["Pounce chatbot", "Page & Gehlbach, 2017"], x: 600, y: 945, start: 74},
  {lines: ["Woebot", "Fitzpatrick et al., 2017"], x: 900, y: 945, start: 78},
  {lines: ["Conversational surveys", "Xiao et al., 2020"], x: 750, y: 1025, start: 82},
  // explanation/trust ∩ conversation
  {lines: ["Citation support", "Gao et al., 2023"], x: 975, y: 650, start: 86},
  {lines: ["Suicide-risk replies", "McBain et al., 2025"], x: 975, y: 725, start: 90},
  // prediction ∩ conversation: the gap
  {lines: ["few systems connect", "a risk model to", "a conversation"], x: 525, y: 655, start: 94, color: C.red, italic: true},
];

export const LitVenn: React.FC<{bg?: string}> = ({bg}) => {
  const pa = useP(0, 20);
  const pb = useP(8, 20);
  const pc = useP(16, 20);
  const pcenter = useP(104, 16);
  return (
    <Canvas w={VENN.w} h={VENN.h} bg={bg}>
      <circle cx={A.x} cy={A.y} r={R} fill={C.blue} fillOpacity={0.08 * pa} stroke={C.blue} strokeWidth={3} opacity={pa} />
      <circle cx={B.x} cy={B.y} r={R} fill={C.green} fillOpacity={0.08 * pb} stroke={C.green} strokeWidth={3} opacity={pb} />
      <circle cx={Cc.x} cy={Cc.y} r={R} fill={C.yellow} fillOpacity={0.14 * pc} stroke={C.yellowEdge} strokeWidth={3} opacity={pc} />
      <Board x={110} y={34} text="Early-warning prediction" size={26} start={4} tone="blue" />
      <Board x={900} y={34} text="Explanation, fairness, trust" size={26} start={12} />
      <Board x={750} y={1124} text="Conversational support" size={26} start={20} anchor="middle" tone="ink" />
      {ITEMS.map((it) => {
        const p = useP(it.start, 12);
        return (
          <g key={it.lines.join()} opacity={p}>
            {it.lines.map((ln, i) => (
              <text key={i} x={it.x} y={it.y + i * 24} fontFamily={FONT} textAnchor="middle"
                fontSize={i === 0 && !it.italic ? 21 : 18} fontWeight={i === 0 && !it.italic ? 700 : 450}
                fontStyle={it.italic ? "italic" : undefined} fill={it.color ?? (i === 0 ? C.ink : C.ink2)}>{ln}</text>
            ))}
          </g>
        );
      })}
      <g opacity={pcenter}>
        <rect x={640} y={478} width={220} height={140} rx={8} fill={C.yellow} stroke={C.ink} strokeWidth={3} />
        <text x={750} y={514} fontFamily={FONT} fontSize={25} fontWeight={800} textAnchor="middle" letterSpacing="0.05em"
          style={{fontVariationSettings: "'wdth' 78"}} fill={C.ink}>THIS PROJECT</text>
        {["reasons seed a", "safety-gated check-in;", "quotes verified"].map((t, i) => (
          <text key={t} x={750} y={548 + i * 24} fontFamily={FONT} fontSize={19} fontWeight={500} textAnchor="middle" fill={C.ink}>{t}</text>
        ))}
      </g>
    </Canvas>
  );
};
