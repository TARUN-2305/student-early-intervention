import React, {createContext, useContext} from "react";
import {Easing, interpolate, useCurrentFrame} from "remotion";
import {C, FONT, MONO} from "../theme";

// When a diagram is rendered as a still (report, slides) every element is fully drawn.
export const StillCtx = createContext(false);
// Offset added to every start frame, so a scene can place a diagram anywhere on its timeline.
export const BaseCtx = createContext(0);
// Diagram time runs at this rate relative to video time, so a build can be stretched over a narrated scene.
export const SpeedCtx = createContext(1);

export const useLocalFrame = (): number => {
  const frame = useCurrentFrame();
  const base = useContext(BaseCtx);
  const speed = useContext(SpeedCtx);
  return (frame - base) * speed;
};

const EASE = Easing.bezier(0.22, 1, 0.36, 1);

export const useP = (start = 0, dur = 18): number => {
  const f = useLocalFrame();
  const still = useContext(StillCtx);
  if (still) return 1;
  return interpolate(f, [start, start + dur], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: EASE,
  });
};

export type ToneKey = "blue" | "wash" | "yellow" | "ywash" | "red" | "ink" | "paper" | "green";
export const TONES: Record<ToneKey, {fill: string; stroke: string; title: string; sub: string; tag: string}> = {
  blue: {fill: C.blue, stroke: C.blue, title: "#ffffff", sub: C.onBlue, tag: C.onBlueMuted},
  wash: {fill: C.blueWash, stroke: C.blue, title: C.blue, sub: C.ink2, tag: C.blue},
  yellow: {fill: C.yellow, stroke: C.ink, title: C.ink, sub: C.ink, tag: C.ink2},
  ywash: {fill: C.yellowWash, stroke: C.yellowEdge, title: C.ink, sub: C.ink2, tag: C.ink2},
  red: {fill: C.redWash, stroke: C.red, title: C.red, sub: C.ink2, tag: C.red},
  ink: {fill: C.ink, stroke: C.ink, title: "#ffffff", sub: "#d4d6cf", tag: "#aeb1a8"},
  paper: {fill: C.surface, stroke: C.ink3, title: C.ink, sub: C.ink2, tag: C.ink3},
  green: {fill: C.greenWash, stroke: C.green, title: C.green, sub: C.ink2, tag: C.green},
};

type Shape = "rect" | "round" | "store" | "external" | "pill" | "circle";

export const Node: React.FC<{
  x: number;
  y: number;
  w: number;
  h: number;
  title?: string;
  sub?: string[];
  tone?: ToneKey;
  shape?: Shape;
  start?: number;
  titleSize?: number;
  subSize?: number;
  tag?: string;
  align?: "center" | "left";
  dashed?: boolean;
  wdth?: number;
}> = ({x, y, w, h, title, sub = [], tone = "paper", shape = "rect", start = 0, titleSize = 30, subSize = 22,
  tag, align = "center", dashed = false, wdth = 84}) => {
  const p = useP(start);
  const t = TONES[tone];
  const lh = subSize * 1.32;
  const tagH = tag ? 26 : 0;
  const titleH = title ? titleSize * 1.1 : 0;
  const gap = title && sub.length ? 10 : 0;
  const blockH = titleH + gap + sub.length * lh;
  const blockTop = y + tagH + (h - tagH - blockH) / 2;
  const ty = blockTop + titleSize * 0.85;
  const subY = (i: number) => blockTop + titleH + gap + subSize * 0.98 + i * lh;
  const cx = align === "center" ? x + w / 2 : x + 22;
  const anchor = align === "center" ? "middle" : "start";
  const sw = shape === "external" ? 4 : 2.5;
  const dash = dashed ? "10 7" : undefined;
  let body: React.ReactNode;
  if (shape === "store") {
    body = (
      <g>
        <rect x={x} y={y} width={w} height={h} fill={t.fill} />
        <path d={`M ${x + w} ${y} H ${x} V ${y + h} H ${x + w}`} fill="none" stroke={t.stroke} strokeWidth={sw} />
        <line x1={x + 64} y1={y} x2={x + 64} y2={y + h} stroke={t.stroke} strokeWidth={1.5} />
      </g>
    );
  } else if (shape === "circle") {
    body = <ellipse cx={x + w / 2} cy={y + h / 2} rx={w / 2} ry={h / 2} fill={t.fill} stroke={t.stroke} strokeWidth={sw} />;
  } else {
    const rx = shape === "round" ? 26 : shape === "pill" ? h / 2 : 6;
    body = (
      <g>
        {shape === "external" ? <rect x={x + 7} y={y + 7} width={w} height={h} rx={rx} fill={C.rule} /> : null}
        <rect x={x} y={y} width={w} height={h} rx={rx} fill={t.fill} stroke={t.stroke} strokeWidth={sw} strokeDasharray={dash} />
      </g>
    );
  }
  // stores carry their id in the left compartment
  const storeShift = shape === "store" ? 34 : 0;
  return (
    <g opacity={p} transform={`translate(0 ${(1 - p) * 14})`}>
      {body}
      {tag && shape !== "store" ? (
        <text x={align === "center" ? x + w / 2 : x + 22} y={y + 26} fill={t.tag} fontFamily={MONO} fontSize={17}
          textAnchor={anchor} letterSpacing="0.02em">{tag}</text>
      ) : null}
      {tag && shape === "store" ? (
        <text x={x + 32} y={y + h / 2 + 9} fill={t.title} fontFamily={FONT} fontSize={26} fontWeight={800}
          textAnchor="middle">{tag}</text>
      ) : null}
      {title ? (
        <text x={cx + storeShift} y={ty} fill={t.title} fontFamily={FONT} fontSize={titleSize} fontWeight={750}
          textAnchor={anchor} style={{fontVariationSettings: `'wdth' ${wdth}`}}>{title}</text>
      ) : null}
      {sub.map((line, i) => (
        <text key={i} x={cx + storeShift} y={subY(i)}
          fill={t.sub} fontFamily={FONT} fontSize={subSize} fontWeight={420} textAnchor={anchor}>{line}</text>
      ))}
    </g>
  );
};

type Pt = [number, number];

const segLen = (a: Pt, b: Pt) => Math.hypot(b[0] - a[0], b[1] - a[1]);

// Orthogonal (or straight) arrow drawn progressively from its first point to its last.
export const Edge: React.FC<{
  pts: Pt[];
  start?: number;
  dur?: number;
  color?: string;
  width?: number;
  dashed?: boolean;
  head?: boolean;
  tail?: boolean;
  label?: string | string[];
  at?: Pt;
  anchor?: "start" | "middle" | "end";
  labelSize?: number;
  labelColor?: string;
  labelBg?: string | null;
}> = ({pts, start = 0, dur = 20, color = C.ink2, width = 2.5, dashed = false, head = true, tail = false, label,
  at, anchor = "middle", labelSize = 19, labelColor, labelBg = null}) => {
  const p = useP(start, dur);
  const pl = useP(start + dur * 0.6, 14);
  const total = pts.slice(1).reduce((s, b, i) => s + segLen(pts[i], b), 0);
  let left = total * p;
  const drawn: Pt[] = [pts[0]];
  for (let i = 1; i < pts.length && left > 0; i++) {
    const L = segLen(pts[i - 1], pts[i]);
    if (left >= L) {
      drawn.push(pts[i]);
      left -= L;
    } else {
      const f = left / L;
      drawn.push([pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * f, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * f]);
      left = 0;
    }
  }
  const arrow = (tip: Pt, from: Pt) => {
    const ang = Math.atan2(tip[1] - from[1], tip[0] - from[0]);
    const s = 9 + width * 2;
    const a1: Pt = [tip[0] - s * Math.cos(ang - 0.42), tip[1] - s * Math.sin(ang - 0.42)];
    const a2: Pt = [tip[0] - s * Math.cos(ang + 0.42), tip[1] - s * Math.sin(ang + 0.42)];
    return <polygon points={`${tip[0]},${tip[1]} ${a1[0]},${a1[1]} ${a2[0]},${a2[1]}`} fill={color} />;
  };
  const d = drawn.map((q, i) => `${i ? "L" : "M"} ${q[0]} ${q[1]}`).join(" ");
  const lines = label === undefined ? [] : Array.isArray(label) ? label : [label];
  const tip = drawn[drawn.length - 1];
  const prev = drawn.length > 1 ? drawn[drawn.length - 2] : pts[0];
  return (
    <g>
      {p > 0 ? (
        <path d={d} fill="none" stroke={color} strokeWidth={width} strokeDasharray={dashed ? "9 7" : undefined}
          strokeLinejoin="round" />
      ) : null}
      {head && p > 0.02 && drawn.length > 1 ? arrow(tip, prev) : null}
      {tail && p > 0.98 ? arrow(pts[0], pts[1]) : null}
      {lines.length && at ? (
        <g opacity={pl}>
          {labelBg
            ? lines.map((ln, i) => {
                const wEst = ln.length * labelSize * 0.47 + 14;
                const x0 = anchor === "middle" ? at[0] - wEst / 2 : anchor === "end" ? at[0] - wEst + 7 : at[0] - 7;
                return <rect key={`b${i}`} x={x0} y={at[1] + i * labelSize * 1.25 - labelSize * 0.95} width={wEst}
                  height={labelSize * 1.25} fill={labelBg} rx={3} />;
              })
            : null}
          {lines.map((ln, i) => (
            <text key={i} x={at[0]} y={at[1] + i * labelSize * 1.25} fill={labelColor ?? C.ink2} fontFamily={FONT}
              fontSize={labelSize} fontWeight={480} textAnchor={anchor}>{ln}</text>
          ))}
        </g>
      ) : null}
    </g>
  );
};

// The motif: a yellow station board with black condensed capitals.
export const Board: React.FC<{x: number; y: number; text: string; size?: number; start?: number; w?: number;
  tone?: "yellow" | "blue" | "red" | "ink"; anchor?: "start" | "middle"}> = ({x, y, text, size = 30, start = 0, w,
  tone = "yellow", anchor = "start"}) => {
  const p = useP(start, 14);
  const width = w ?? text.length * size * 0.56 + size * 1.2;
  const h = size * 1.55;
  const x0 = anchor === "middle" ? x - width / 2 : x;
  const fill = tone === "yellow" ? C.yellow : tone === "blue" ? C.blue : tone === "red" ? C.red : C.ink;
  const fg = tone === "yellow" ? C.ink : "#ffffff";
  return (
    <g opacity={p} transform={`translate(${(1 - p) * -16} 0)`}>
      <rect x={x0} y={y} width={width} height={h} fill={fill} stroke={tone === "yellow" ? C.ink : fill} strokeWidth={3} rx={3} />
      <text x={x0 + width / 2} y={y + h * 0.7} fill={fg} fontFamily={FONT} fontSize={size} fontWeight={800}
        textAnchor="middle" letterSpacing="0.05em" style={{fontVariationSettings: "'wdth' 78"}}>{text.toUpperCase()}</text>
    </g>
  );
};

export const Txt: React.FC<{x: number; y: number; children: React.ReactNode; size?: number; color?: string;
  weight?: number; anchor?: "start" | "middle" | "end"; start?: number; mono?: boolean; wdth?: number;
  italic?: boolean}> = ({x, y, children, size = 22, color = C.ink2, weight = 450, anchor = "start", start = 0,
  mono = false, wdth = 100, italic = false}) => {
  const p = useP(start, 14);
  return (
    <text x={x} y={y} fill={color} fontFamily={mono ? MONO : FONT} fontSize={size} fontWeight={weight}
      textAnchor={anchor} opacity={p} fontStyle={italic ? "italic" : undefined}
      style={{fontVariationSettings: `'wdth' ${wdth}`}}>{children}</text>
  );
};

export const Canvas: React.FC<{w: number; h: number; bg?: string; children: React.ReactNode}> = ({w, h, bg, children}) => (
  <svg viewBox={`0 0 ${w} ${h}`} width="100%" height="100%" style={{display: "block", background: bg}}>
    {children}
  </svg>
);
