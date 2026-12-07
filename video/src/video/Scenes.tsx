import React from "react";
import {AbsoluteFill, Easing, Img, interpolate, Sequence as RSequence, staticFile, useCurrentFrame} from "remotion";
import {C, FONT, MONO} from "../theme";
import {BaseCtx, SpeedCtx} from "../kit/diagram";
import {Browser, Shot} from "./Browser";
import {CONTENT, TL} from "./Frame";
import {LitVenn, VENN} from "../diagrams/LitVenn";
import {Timeline, TL as TLD} from "../diagrams/Timeline";
import {PIPE, Pipeline} from "../diagrams/Pipeline";
import {ARCH, Architecture} from "../diagrams/Architecture";
import {SEQ, Sequence as SeqDiagram} from "../diagrams/Sequence";

const EASE = Easing.bezier(0.22, 1, 0.36, 1);
const clamp = {extrapolateLeft: "clamp", extrapolateRight: "clamp"} as const;

// narration span of a scene, so visuals can be placed at a fraction of what is being said
const span = (id: string) => {
  const s = TL.scenes.find((x) => x.id === id)!;
  const a0 = s.audioFrom;
  const a1 = a0 + Math.round(s.audioSeconds * TL.fps);
  return {dur: s.dur, at: (f: number) => Math.round(a0 + (a1 - a0) * f)};
};

const useIn = (start: number, len = 16) => interpolate(useCurrentFrame(), [start, start + len], [0, 1], {...clamp, easing: EASE});

const Board: React.FC<{text: string; start: number; size?: number; tone?: "yellow" | "blue" | "ink" | "red"; style?: React.CSSProperties}> =
  ({text, start, size = 40, tone = "yellow", style}) => {
    const p = useIn(start);
    const bg = tone === "yellow" ? C.yellow : tone === "blue" ? C.blue : tone === "red" ? C.red : C.ink;
    return (
      <div style={{display: "inline-block", background: bg, color: tone === "yellow" ? C.ink : "#fff",
        border: `3px solid ${tone === "yellow" ? C.ink : bg}`, borderRadius: 4, padding: `${size * 0.12}px ${size * 0.5}px`,
        fontFamily: FONT, fontWeight: 800, fontSize: size, letterSpacing: "0.05em", fontVariationSettings: "'wdth' 78",
        textTransform: "uppercase", opacity: p, transform: `translateY(${(1 - p) * 16}px)`, whiteSpace: "nowrap", ...style}}>{text}</div>
    );
  };

const Text: React.FC<{start: number; size?: number; color?: string; weight?: number; children: React.ReactNode;
  style?: React.CSSProperties}> = ({start, size = 30, color = C.ink, weight = 450, children, style}) => {
  const p = useIn(start);
  return (
    <div style={{fontFamily: FONT, fontSize: size, color, fontWeight: weight, lineHeight: 1.3, opacity: p,
      transform: `translateY(${(1 - p) * 12}px)`, ...style}}>{children}</div>
  );
};

// A diagram scaled into the content area, with its build stretched over part of the scene.
const Stage: React.FC<{w: number; h: number; build: number; from: number; to: number; box?: {x: number; y: number; w: number; h: number};
  zoom?: {from: number; to: number; s: number; fx: number; fy: number}; children: React.ReactNode}> =
  ({w, h, build, from, to, box = CONTENT, zoom, children}) => {
    const frame = useCurrentFrame();
    const scale = Math.min(box.w / w, box.h / h);
    const z = zoom ? interpolate(frame, [zoom.from, zoom.to], [0, 1], {...clamp, easing: Easing.bezier(0.45, 0, 0.25, 1)}) : 0;
    const s = 1 + ((zoom?.s ?? 1) - 1) * z;
    const fx = zoom ? zoom.fx * w : w / 2;
    const fy = zoom ? zoom.fy * h : h / 2;
    return (
      <div style={{position: "absolute", left: box.x + (box.w - w * scale) / 2, top: box.y + (box.h - h * scale) / 2,
        width: w * scale, height: h * scale, overflow: "hidden"}}>
        <div style={{width: w, height: h, transformOrigin: "0 0", transform: `scale(${scale})`}}>
          <div style={{width: w, height: h, transformOrigin: `${fx}px ${fy}px`,
            transform: `translate(${(w / 2 - fx) * z}px, ${(h / 2 - fy) * z}px) scale(${s})`}}>
            <BaseCtx.Provider value={from}>
              <SpeedCtx.Provider value={build / Math.max(to - from, 1)}>{children}</SpeedCtx.Provider>
            </BaseCtx.Provider>
          </div>
        </div>
      </div>
    );
  };

const Figure: React.FC<{src: string; start: number; x: number; y: number; w: number; h: number; zoom?: number}> =
  ({src, start, x, y, w, h, zoom = 1.0}) => {
    const frame = useCurrentFrame();
    const p = useIn(start, 20);
    const z = interpolate(frame, [start, start + 300], [1, zoom], clamp);
    return (
      <div style={{position: "absolute", left: x, top: y, width: w, height: h, opacity: p, overflow: "hidden",
        background: C.surface, borderRadius: 10, boxShadow: "0 10px 30px rgba(22,24,29,0.12)"}}>
        <Img src={staticFile(src)} style={{width: "100%", height: "100%", objectFit: "contain", transform: `scale(${z})`}} />
      </div>
    );
  };

const Stat: React.FC<{value: string; label: string; start: number; tone?: "blue" | "yellow" | "red" | "paper"; w?: number}> =
  ({value, label, start, tone = "paper", w = 520}) => {
    const p = useIn(start, 18);
    const bg = tone === "blue" ? C.blue : tone === "yellow" ? C.yellow : tone === "red" ? C.redWash : C.surface;
    const fg = tone === "blue" ? "#fff" : tone === "red" ? C.red : C.ink;
    return (
      <div style={{width: w, background: bg, border: `2.5px solid ${tone === "paper" ? C.rule : tone === "red" ? C.red : bg}`,
        borderRadius: 10, padding: "22px 28px", opacity: p, transform: `translateY(${(1 - p) * 20}px)`}}>
        <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 78, lineHeight: 1, color: fg, fontVariationSettings: "'wdth' 82"}}>{value}</div>
        <div style={{fontFamily: FONT, fontSize: 27, marginTop: 10, color: tone === "blue" ? C.onBlue : C.ink2, lineHeight: 1.25}}>{label}</div>
      </div>
    );
  };

// ------------------------------------------------------------------------------------------------ scenes
export const TitleScene: React.FC = () => {
  const {at} = span("title");
  const steps = ["Flag early", "Explain why", "Talk to understand", "Plan with a human"];
  return (
    <AbsoluteFill>
      <div style={{position: "absolute", left: 160, top: 170, width: 1600}}>
        <Board text="Summer internship · Review 2" start={4} size={30} />
        <Text start={14} size={76} weight={800} style={{marginTop: 34, fontVariationSettings: "'wdth' 82", lineHeight: 1.05}}>
          AI-based student performance prediction<br />and early intervention</Text>
        <Text start={26} size={36} color={C.ink2} style={{marginTop: 18}}>using academic and wellbeing student data</Text>
      </div>
      <div style={{position: "absolute", left: 160, top: 560, display: "flex", gap: 26, alignItems: "center"}}>
        {steps.map((s, i) => (
          <React.Fragment key={s}>
            <Board text={s} start={at(0.12) + i * 16} size={34} tone={i === 3 ? "blue" : "yellow"} />
            {i < 3 ? <Text start={at(0.12) + i * 16 + 8} size={40} color={C.ink3}>→</Text> : null}
          </React.Fragment>
        ))}
      </div>
      <div style={{position: "absolute", left: 160, top: 720, width: 1600}}>
        <Text start={at(0.45)} size={32} weight={700}>Tarun R · 1RV23CS271 · Department of CSE, RV College of Engineering</Text>
        <Text start={at(0.5)} size={26} color={C.ink2} style={{marginTop: 8}}>
          RVCE–Boston Centre of Excellence in AI Research and Business Solutions · Guide: Prof. Mekhala Vinod Purohit</Text>
      </div>
    </AbsoluteFill>
  );
};

export const ProblemScene: React.FC = () => {
  const {at} = span("problem");
  const frame = useCurrentFrame();
  const X0 = 200, X1 = 1720, Y = 420;
  const dx = (d: number) => X0 + (d / 250) * (X1 - X0);
  const track = interpolate(frame, [at(0), at(0.15)], [0, 1], {...clamp, easing: EASE});
  const train = interpolate(frame, [at(0.05), at(0.28)], [0, 175], clamp);
  return (
    <AbsoluteFill>
      <svg width={1920} height={1080} style={{position: "absolute"}}>
        {Array.from({length: Math.floor((X1 - X0) * track / 18)}, (_, i) => (
          <line key={i} x1={X0 + i * 18} y1={Y - 10} x2={X0 + i * 18} y2={Y + 10} stroke={C.ink3} strokeWidth={3} />
        ))}
        <line x1={X0} y1={Y - 5} x2={X0 + (X1 - X0) * track} y2={Y - 5} stroke={C.ink} strokeWidth={3} />
        <line x1={X0} y1={Y + 5} x2={X0 + (X1 - X0) * track} y2={Y + 5} stroke={C.ink} strokeWidth={3} />
        <g transform={`translate(${dx(train)} ${Y - 32})`}>
          <rect x={-44} y={0} width={88} height={24} rx={5} fill={C.yellow} stroke={C.ink} strokeWidth={2.5} />
        </g>
        <g opacity={useIn(at(0.12))}>
          <line x1={dx(170)} y1={Y - 20} x2={dx(170)} y2={Y - 150} stroke={C.red} strokeWidth={3} strokeDasharray="8 6" />
          <text x={dx(170)} y={Y - 165} fill={C.red} fontFamily={FONT} fontSize={30} fontWeight={700} textAnchor="middle">marks have fallen: usually noticed here</text>
        </g>
        <g opacity={useIn(at(0.62))}>
          <line x1={dx(28)} y1={Y - 20} x2={dx(28)} y2={Y - 110} stroke={C.blue} strokeWidth={3} />
          <text x={dx(28) - 20} y={Y - 125} fill={C.blue} fontFamily={FONT} fontSize={30} fontWeight={700}>this project: flag here, at day 28</text>
        </g>
        <text x={X0} y={Y + 60} fill={C.ink3} fontFamily={FONT} fontSize={24}>course starts</text>
        <text x={X1} y={Y + 60} fill={C.ink3} fontFamily={FONT} fontSize={24} textAnchor="end">course ends (day 234–269)</text>
      </svg>
      <div style={{position: "absolute", left: 200, top: 560, display: "flex", gap: 36}}>
        {[["Too late", "a struggling student is noticed after marks fall"],
          ["A score says nothing", "a number alone doesn't say why, or what would help"],
          ["The student is never asked", "academic data and how the student is doing are seen apart"]].map(([h, d], i) => (
          <div key={h} style={{width: 480, background: C.surface, border: `2.5px solid ${C.rule}`, borderRadius: 10, padding: "20px 24px",
            opacity: useIn(at(0.2 + i * 0.13)), transform: `translateY(${(1 - useIn(at(0.2 + i * 0.13))) * 18}px)`}}>
            <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 36, color: C.red, fontVariationSettings: "'wdth' 84"}}>{h}</div>
            <div style={{fontFamily: FONT, fontSize: 27, color: C.ink2, marginTop: 6, lineHeight: 1.3}}>{d}</div>
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};

export const FlowScene: React.FC = () => {
  const {at} = span("flow");
  const steps = [
    {t: "Flag early", d: "A calibrated model estimates the chance of failing or withdrawing at day 28, 56 and 84", f: 0.1},
    {t: "Explain why", d: "SHAP reasons in plain words, and a what-if on things a student controls", f: 0.3},
    {t: "Talk to understand", d: "A short private check-in by text or voice, seeded by those reasons", f: 0.45},
    {t: "Plan with a human", d: "A grounded report; the mentor, not the model, decides the next step", f: 0.75},
  ];
  return (
    <AbsoluteFill>
      <div style={{position: "absolute", left: 90, top: 250, display: "flex", gap: 30}}>
        {steps.map((s, i) => {
          const p = useIn(at(s.f), 20);
          return (
            <div key={s.t} style={{width: 410, opacity: p, transform: `translateY(${(1 - p) * 24}px)`}}>
              <div style={{fontFamily: MONO, fontSize: 24, color: C.ink3, marginBottom: 10}}>step {i + 1}</div>
              <Board text={s.t} start={at(s.f)} size={33} tone={i === 3 ? "blue" : "yellow"} />
              <div style={{height: 6, background: i === 3 ? C.blue : C.yellow, marginTop: 26, borderRadius: 3}} />
              <div style={{fontFamily: FONT, fontSize: 31, color: C.ink, marginTop: 24, lineHeight: 1.3}}>{s.d}</div>
            </div>
          );
        })}
      </div>
      <div style={{position: "absolute", left: 90, top: 760}}>
        <Text start={at(0.85)} size={30} color={C.ink2}>The estimate only prioritises a supportive conversation. It decides nothing on its own.</Text>
      </div>
    </AbsoluteFill>
  );
};

export const LiteratureScene: React.FC = () => {
  const {at} = span("literature");
  const pts: [string, string, number][] = [
    ["Early-warning systems", "stop at a flag or a generic message", 0.12],
    ["Explanation and fairness", "stays on the staff screen; explainers disagree", 0.36],
    ["Conversational agents", "ask everyone the same questions", 0.55],
  ];
  return (
    <AbsoluteFill>
      <Stage w={VENN.w} h={VENN.h} build={120} from={at(0)} to={at(0.8)} box={{x: 40, y: 92, w: 1100, h: 850}}>
        <LitVenn />
      </Stage>
      <div style={{position: "absolute", left: 1170, top: 170, width: 700}}>
        <Text start={at(0.02)} size={30} color={C.ink3} weight={600}>35 sources, three lines of work</Text>
        {pts.map(([h, d, f]) => (
          <div key={h} style={{marginTop: 34}}>
            <Text start={at(f)} size={38} weight={800} style={{fontVariationSettings: "'wdth' 86"}}>{h}</Text>
            <Text start={at(f) + 6} size={30} color={C.ink2}>{d}</Text>
          </div>
        ))}
        <div style={{marginTop: 46}}>
          <Board text="The gap" start={at(0.78)} size={32} />
          <Text start={at(0.8)} size={32} weight={600} style={{marginTop: 14}}>
            A calibrated model's own reasons, seeding a safety-gated conversation</Text>
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const DataScene: React.FC = () => {
  const {at} = span("data");
  return (
    <AbsoluteFill>
      <div style={{position: "absolute", left: 110, top: 130, display: "flex", gap: 22}}>
        {[["32,593", "course registrations"], ["22", "course presentations, 2013–14"], ["10.6 M", "click records"]].map(([v, l], i) => (
          <Stat key={l} value={v} label={l} start={at(0.02 + i * 0.06)} w={520} tone={i === 0 ? "blue" : "paper"} />
        ))}
      </div>
      <Stage w={TLD.w} h={TLD.h} build={112} from={at(0.22)} to={at(0.95)} box={{x: 60, y: 350, w: 1800, h: 600}}>
        <Timeline cutoff={56} train />
      </Stage>
    </AbsoluteFill>
  );
};

export const ModelsScene: React.FC = () => {
  const {at} = span("models");
  const frame = useCurrentFrame();
  const partA = interpolate(frame, [at(0.4), at(0.45)], [1, 0], clamp);
  return (
    <AbsoluteFill>
      <div style={{opacity: partA}}>
        <Stage w={PIPE.w} h={PIPE.h} build={66} from={at(0)} to={at(0.3)} box={{x: 80, y: 150, w: 1760, h: 700}}>
          <Pipeline />
        </Stage>
      </div>
      {frame > at(0.4) ? (
        <>
          <Figure src="figs/fig_model_tie.png" start={at(0.42)} x={80} y={120} w={1000} h={720} zoom={1.03} />
          <div style={{position: "absolute", left: 1130, top: 150, width: 720}}>
            <Text start={at(0.44)} size={34} weight={700}>From day 56 the four families are within about 0.02 PR-AUC</Text>
            <Text start={at(0.5)} size={28} color={C.ink2} style={{marginTop: 12}}>so the simplest adequate model is served</Text>
            <div style={{marginTop: 36, display: "flex", flexDirection: "column", gap: 20}}>
              <Stat value="88%" label="of 2014 students who went on to fail or withdraw were flagged at day 56" start={at(0.78)} tone="blue" w={700} />
              <Stat value="3 : 1" label="a missed student costs three unneeded check-ins" start={at(0.62)} w={700} />
            </div>
          </div>
        </>
      ) : null}
    </AbsoluteFill>
  );
};

export const FairnessScene: React.FC = () => {
  const {at} = span("fairness");
  return (
    <AbsoluteFill>
      <Figure src="figs/fig_fairness_served.png" start={at(0)} x={60} y={120} w={1180} h={520} />
      <div style={{position: "absolute", left: 1280, top: 140, width: 580}}>
        <Text start={at(0.05)} size={30} color={C.ink2}>Pooled re-audit over every fold, with 95% intervals</Text>
        <div style={{marginTop: 30, display: "flex", gap: 18}}>
          <Stat value="68%" label="false alarms, female students" start={at(0.35)} tone="red" w={280} />
          <Stat value="52%" label="false alarms, male students" start={at(0.42)} w={280} />
        </div>
        <Text start={at(0.5)} size={26} color={C.ink3} style={{marginTop: 12}}>day 56, served model without demographic inputs</Text>
      </div>
      <div style={{position: "absolute", left: 60, top: 690, width: 1800, display: "flex", gap: 24}}>
        <Board text="Removing demographics did not remove the gap" start={at(0.6)} size={32} tone="ink" />
      </div>
      <div style={{position: "absolute", left: 60, top: 780, width: 1800}}>
        <Text start={at(0.78)} size={32}>So the gap is published in the app's About page, and every flag only starts a conversation.</Text>
      </div>
    </AbsoluteFill>
  );
};

export const ArchitectureScene: React.FC = () => {
  const {at} = span("architecture");
  return (
    <AbsoluteFill>
      <Stage w={ARCH.w} h={ARCH.h} build={140} from={at(0)} to={at(0.62)} box={{x: 60, y: 96, w: 1800, h: 850}}
        zoom={{from: at(0.7), to: at(0.82), s: 2.1, fx: 670 / 1600, fy: 670 / 1050}}>
        <Architecture />
      </Stage>
    </AbsoluteFill>
  );
};

const SHOT_ASPECT: Record<string, number> = {
  "cohort-full.png": 3162 / 1440, "student-full.png": 1275 / 1440, "invite.png": 936 / 1440, "checkin-full.png": 2689 / 1440,
  "summary.png": 969 / 1440, "report-full.png": 2550 / 1440, "safety-stop.png": 900 / 1440, "about-full.png": 3039 / 1440,
};

const shots = (id: string, list: Omit<Shot, "from" | "to">[], cuts: number[]): Shot[] => {
  const {at} = span(id);
  return list.map((s, i) => ({...s, aspect: SHOT_ASPECT[s.src], from: i === 0 ? 0 : at(cuts[i - 1]), to: i === list.length - 1 ? span(id).dur : at(cuts[i])}));
};

export const MentorScene: React.FC = () => (
  <AbsoluteFill>
    <Browser shots={shots("mentor", [
      {src: "cohort.png", url: "localhost:8000/mentor?cp=week_8", label: "Mentor · cohort chart",
        cam: [{s: 1, fx: 0.5, fy: 0}, {s: 1.35, fx: 0.55, fy: 0.45}],
        boxes: [{x: 0.4, y: 0.06, w: 0.1, h: 0.09, at: 0.12, label: "checkpoint"}, {x: 0.2, y: 0.33, w: 0.53, h: 0.27, at: 0.45, label: "plain reasons"}]},
      {src: "student.png", url: "localhost:8000/mentor/students/BBB-2014J-675059", label: "Mentor · one student",
        cam: [{s: 1, fx: 0.5, fy: 0}, {s: 1.25, fx: 0.62, fy: 0.4}],
        boxes: [{x: 0.33, y: 0.255, w: 0.62, h: 0.2, at: 0.3, label: "calibrated estimate"}]},
      {src: "student-why.png", url: "localhost:8000/mentor/students/BBB-2014J-675059#why", label: "Why the model estimates this",
        cam: [{s: 1, fx: 0.5, fy: 0.2}, {s: 1.2, fx: 0.62, fy: 0.3}]},
      {src: "student-whatif.png", url: "localhost:8000/mentor/students/BBB-2014J-675059#whatif", label: "What-if",
        cam: [{s: 1, fx: 0.5, fy: 0.3}]},
      {src: "student-whatif-changed.png", url: "localhost:8000/mentor/students/BBB-2014J-675059#whatif", label: "What-if",
        cam: [{s: 1, fx: 0.5, fy: 0.3}, {s: 1.25, fx: 0.6, fy: 0.8}],
        boxes: [{x: 0.237, y: 0.842, w: 0.736, h: 0.085, at: 0.25, label: "93% → 46%: a model scenario"}]},
      {src: "student-invite-confirm.png", url: "localhost:8000/mentor/students/BBB-2014J-675059", label: "Invite to a check-in",
        cam: [{s: 1, fx: 0.5, fy: 0.2}, {s: 1.3, fx: 0.2, fy: 0.5}]},
    ], [0.18, 0.36, 0.5, 0.6, 0.84])} />
  </AbsoluteFill>
);

export const StudentScene: React.FC = () => (
  <AbsoluteFill>
    <Browser shots={shots("student", [
      {src: "invite-agreed.png", url: "localhost:8000/invite", label: "Student · invitation",
        cam: [{s: 1, fx: 0.4, fy: 0.2}, {s: 1.25, fx: 0.3, fy: 0.5}]},
      {src: "checkin-start.png", url: "localhost:8000/checkin", label: "Student · check-in",
        cam: [{s: 1.15, fx: 0.42, fy: 0.25}, {s: 1.15, fx: 0.42, fy: 0.6}]},
      {src: "checkin-typing.png", url: "localhost:8000/checkin", label: "Typed answer", cam: [{s: 1.2, fx: 0.45, fy: 0.75}]},
      {src: "checkin-recording.png", url: "localhost:8000/checkin", label: "Voice answer", cam: [{s: 1.25, fx: 0.45, fy: 0.85}]},
      {src: "checkin-voice-transcribed.png", url: "localhost:8000/checkin", label: "Transcribed locally",
        cam: [{s: 1.25, fx: 0.45, fy: 0.85}], boxes: [{x: 0.15, y: 0.86, w: 0.66, h: 0.12, at: 0.2, label: "the student checks the words"}]},
      {src: "checkin-06.png", url: "localhost:8000/checkin", label: "Follow-up questions", cam: [{s: 1.15, fx: 0.45, fy: 0.3}, {s: 1.15, fx: 0.45, fy: 0.9}]},
      {src: "checkin-12.png", url: "localhost:8000/checkin", label: "Closing", cam: [{s: 1.15, fx: 0.45, fy: 0.6}, {s: 1.15, fx: 0.45, fy: 1}]},
      {src: "summary.png", url: "localhost:8000/checkin/summary", label: "Own summary first", cam: [{s: 1.05, fx: 0.4, fy: 0}, {s: 1.05, fx: 0.4, fy: 1}]},
      {src: "summary-shared.png", url: "localhost:8000/checkin/summary", label: "Shared by choice", cam: [{s: 1.2, fx: 0.35, fy: 0.85}]},
    ], [0.12, 0.27, 0.36, 0.44, 0.56, 0.7, 0.8, 0.93])} />
  </AbsoluteFill>
);

export const ReportScene: React.FC = () => {
  const {at, dur} = span("report");
  const frame = useCurrentFrame();
  const seqOpacity = interpolate(frame, [at(0.34), at(0.38)], [1, 0], clamp);
  return (
    <AbsoluteFill>
      <div style={{opacity: seqOpacity}}>
        <Stage w={SEQ.w} h={SEQ.h} build={152} from={at(0)} to={at(0.32)} box={{x: 60, y: 96, w: 1800, h: 850}}>
          <SeqDiagram />
        </Stage>
      </div>
      <RSequence from={at(0.36)} layout="none">
        <Browser shots={[
          {src: "report.png", from: at(0.36), to: at(0.62), url: "localhost:8000/mentor/reports", label: "Mentor · shared report",
            cam: [{s: 1, fx: 0.5, fy: 0}, {s: 1.4, fx: 0.55, fy: 0.55}],
            boxes: [{x: 0.475, y: 0.38, w: 0.24, h: 0.3, at: 0.35, label: "the student's own words"}]},
          {src: "report-transcript.png", from: at(0.62), to: at(0.82), url: "localhost:8000/mentor/reports", label: "Full conversation",
            cam: [{s: 1.1, fx: 0.5, fy: 0.2}, {s: 1.1, fx: 0.5, fy: 0.8}]},
          {src: "report-followup.png", from: at(0.82), to: dur, url: "localhost:8000/mentor/reports", label: "Follow-up recorded",
            cam: [{s: 1.2, fx: 0.4, fy: 0.5}]},
        ].map((s) => ({...s, from: s.from - at(0.36), to: s.to - at(0.36)}))} />
      </RSequence>
    </AbsoluteFill>
  );
};

export const SafetyScene: React.FC = () => (
  <AbsoluteFill>
    <Browser shots={shots("safety", [
      {src: "safety-stop.png", url: "localhost:8000/checkin", label: "Check-in paused", aspect: 900 / 1440,
        cam: [{s: 1, fx: 0.45, fy: 0.3}, {s: 1.3, fx: 0.46, fy: 0.72}],
        boxes: [{x: 0.214, y: 0.599, w: 0.489, h: 0.304, at: 0.25, label: "helpline at once"}]},
      {src: "cohort-urgent.png", url: "localhost:8000/mentor", label: "Mentor chart", cam: [{s: 1.15, fx: 0.55, fy: 0.3}],
        boxes: [{x: 0.213, y: 0.337, w: 0.761, h: 0.059, at: 0.2, label: "contact today"}]},
      {src: "report-urgent.png", url: "localhost:8000/mentor/reports", label: "Urgent note", cam: [{s: 1.15, fx: 0.3, fy: 0.45}]},
    ], [0.42, 0.72])} />
  </AbsoluteFill>
);

export const EvaluationScene: React.FC = () => {
  const {at} = span("evaluation");
  const frame = useCurrentFrame();
  const bars = [{l: "1.5B fixed", v: 40, c: C.board}, {l: "1.5B adaptive", v: 70, c: C.blue2},
    {l: "4B fixed", v: 60, c: C.board}, {l: "4B adaptive", v: 80, c: C.blue}];
  const X = 140, Y = 820, H = 560, BW = 170, GAP = 70;
  return (
    <AbsoluteFill>
      <svg width={1920} height={1080} style={{position: "absolute"}}>
        <text x={X} y={160} fontFamily={FONT} fontSize={32} fontWeight={700} fill={C.ink}>Hidden issue among the check-in's top two areas</text>
        {[0, 25, 50, 75, 100].map((g) => (
          <g key={g}>
            <line x1={X} x2={X + 4 * (BW + GAP)} y1={Y - (H * g) / 100} y2={Y - (H * g) / 100} stroke={C.ruleSoft} strokeWidth={2} />
            <text x={X - 14} y={Y - (H * g) / 100 + 8} fontFamily={FONT} fontSize={22} fill={C.ink3} textAnchor="end">{g}%</text>
          </g>
        ))}
        {bars.map((b, i) => {
          const p = interpolate(frame, [at(0.3 + i * 0.06), at(0.36 + i * 0.06)], [0, 1], {...clamp, easing: EASE});
          const h = (H * b.v * p) / 100;
          const x = X + 30 + i * (BW + GAP);
          return (
            <g key={b.l}>
              <rect x={x} y={Y - h} width={BW} height={h} rx={4} fill={b.c} />
              <text x={x + BW / 2} y={Y - h - 14} fontFamily={FONT} fontSize={36} fontWeight={800} fill={C.ink} textAnchor="middle" opacity={p}>{b.v}%</text>
              <text x={x + BW / 2} y={Y + 36} fontFamily={FONT} fontSize={24} fill={C.ink2} textAnchor="middle">{b.l}</text>
            </g>
          );
        })}
        <g opacity={useIn(at(0.52))}>
          <line x1={X} x2={X + 4 * (BW + GAP)} y1={Y - H * 0.333} y2={Y - H * 0.333} stroke={C.red} strokeWidth={3} strokeDasharray="10 8" />
          <text x={X + 4 * (BW + GAP) + 10} y={Y - H * 0.333 + 8} fontFamily={FONT} fontSize={24} fontWeight={700} fill={C.red}>chance 33%</text>
        </g>
      </svg>
      <div style={{position: "absolute", left: 1210, top: 150, width: 650, display: "flex", flexDirection: "column", gap: 22}}>
        <Stat value="14" label="synthetic students: one hidden difficulty each, or a crisis" start={at(0.04)} w={650} />
        <Stat value="0" label="false alarms in ordinary conversations" start={at(0.66)} tone="blue" w={650} />
        <Stat value="Weakest" label="crisis detection: indirect hints can slip past; a person stays in the loop" start={at(0.78)} tone="red" w={650} />
      </div>
    </AbsoluteFill>
  );
};

export const ResourcesScene: React.FC = () => {
  const {at} = span("resources");
  const tiles: [string, string, number, "blue" | "yellow" | "paper"][] = [
    ["8 GB", "laptop memory, no graphics card", 0.04, "blue"],
    ["0.5–2.4 s", "to train and calibrate one model", 0.24, "paper"],
    ["< 0.02 ms", "to score one student", 0.32, "paper"],
    ["0.8 GB", "memory of the local 1.5B interviewer", 0.42, "paper"],
    ["≈ 2.5 Wh", "all measured tasks together (CodeCarbon estimate)", 0.58, "yellow"],
    ["Local", "language model and speech-to-text on the laptop", 0.75, "paper"],
  ];
  return (
    <AbsoluteFill>
      <div style={{position: "absolute", left: 90, top: 140, display: "grid", gridTemplateColumns: "repeat(3, 560px)", gap: 30}}>
        {tiles.map(([v, l, f, tone]) => <Stat key={v} value={v} label={l} start={at(f)} tone={tone} w={560} />)}
      </div>
    </AbsoluteFill>
  );
};

export const CloseScene: React.FC = () => {
  const {at} = span("close");
  const steps = ["Flag early", "Explain why", "Talk to understand", "Plan with a human"];
  return (
    <AbsoluteFill>
      <div style={{position: "absolute", left: 160, top: 170, width: 1600}}>
        <Text start={at(0)} size={34} color={C.ink2}>Trained on UK distance learners: local data and a consented pilot come before any real use.</Text>
      </div>
      <div style={{position: "absolute", left: 160, top: 380, display: "flex", flexDirection: "column", gap: 22}}>
        {steps.map((s, i) => <Board key={s} text={s} start={at(0.42 + i * 0.09)} size={52} tone={i === 3 ? "blue" : "yellow"} />)}
      </div>
      <div style={{position: "absolute", left: 1100, top: 470, width: 700}}>
        <Text start={at(0.85)} size={64} weight={800}>Thank you</Text>
        <Text start={at(0.9)} size={30} color={C.ink2} style={{marginTop: 10}}>Tarun R · 1RV23CS271 · RVCE</Text>
      </div>
    </AbsoluteFill>
  );
};
