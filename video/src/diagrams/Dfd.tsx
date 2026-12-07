import React from "react";
import {C, FONT} from "../theme";
import {Canvas, Edge, Node, Txt, useP} from "../kit/diagram";

export const DFD0 = {w: 1600, h: 900};

// Level 0: the whole system as one process and the outside parties it exchanges data with.
export const Dfd0: React.FC<{bg?: string}> = ({bg}) => {
  const p = useP(0, 20);
  return (
    <Canvas w={DFD0.w} h={DFD0.h} bg={bg}>
      <g opacity={p}>
        <ellipse cx={800} cy={450} rx={180} ry={150} fill={C.blue} stroke={C.blue} strokeWidth={3} />
        <text x={800} y={372} fill={C.onBlueMuted} fontFamily={FONT} fontSize={24} fontWeight={700} textAnchor="middle">0</text>
        <text x={800} y={440} fill="#fff" fontFamily={FONT} fontSize={36} fontWeight={760} textAnchor="middle"
          style={{fontVariationSettings: "'wdth' 84"}}>Early-warning</text>
        <text x={800} y={484} fill="#fff" fontFamily={FONT} fontSize={36} fontWeight={760} textAnchor="middle"
          style={{fontVariationSettings: "'wdth' 84"}}>and check-in system</text>
      </g>
      <Node x={60} y={60} w={380} h={120} shape="external" title="OULAD dataset" sub={["Open University, CC BY 4.0"]} start={10} />
      <Node x={1160} y={60} w={380} h={120} shape="external" title="Local LLM runtime" sub={["Ollama · qwen2.5 1.5B"]} start={14} />
      <Node x={60} y={390} w={270} h={120} shape="external" title="Mentor" start={18} />
      <Node x={1270} y={390} w={270} h={120} shape="external" title="Student" start={22} />
      <Node x={610} y={760} w={380} h={110} shape="external" title="Speech-to-text" sub={["faster-whisper, local (default)"]} start={26} />

      <Edge pts={[[442, 184], [662, 342]]} start={34} label={["registrations, scores,", "clicks up to the cutoff day"]}
        at={[528, 292]} anchor="end" />
      <Edge pts={[[925, 336], [1178, 186]]} start={40} label={["one answer +", "fixed prompt"]} at={[1010, 232]} anchor="end" />
      <Edge pts={[[1212, 190], [948, 356]]} start={46} label={["assessment JSON, follow-up", "wording, safety rating"]}
        at={[1074, 312]} anchor="start" />
      <Edge pts={[[622, 425], [334, 425]]} start={52} label={["ranked chart, reasons,", "reports, urgent note"]} at={[478, 388]} />
      <Edge pts={[[334, 478], [622, 478]]} start={58} label={["checkpoint, what-if edits,", "invitation, follow-up"]} at={[478, 508]} />
      <Edge pts={[[978, 425], [1266, 425]]} start={64} label={["questions, own summary,", "helpline on a safety stop"]} at={[1122, 388]} />
      <Edge pts={[[1266, 478], [978, 478]]} start={70} label={["consent, answers (text", "or audio), share choice"]} at={[1122, 508]} />
      <Edge pts={[[785, 600], [785, 756]]} start={76} label="audio clip" at={[770, 690]} anchor="end" />
      <Edge pts={[[815, 756], [815, 600]]} start={82} label="transcript" at={[830, 690]} anchor="start" />
    </Canvas>
  );
};

export const DFD1A = {w: 1600, h: 790};

// Level 1, academic side.
export const Dfd1a: React.FC<{bg?: string}> = ({bg}) => (
  <Canvas w={DFD1A.w} h={DFD1A.h} bg={bg}>
    <Node x={40} y={70} w={230} h={130} shape="external" title="OULAD" sub={["7 tables,", "10.6 M click rows"]} start={0} />
    <Node x={330} y={70} w={290} h={130} shape="round" tone="wash" tag="1.0" title="Build features"
      sub={["one row per student", "events ≤ cutoff day only"]} start={8} />
    <Node x={680} y={70} w={250} h={130} shape="store" tag="D1" title="Checkpoint" sub={["tables (parquet)", "day 28 · 56 · 84"]} start={16} />
    <Node x={990} y={70} w={310} h={130} shape="round" tone="wash" tag="2.0 · offline" title="Train and check"
      sub={["grouped splits · isotonic", "3:1 threshold · fairness audit"]} subSize={20} start={24} />
    <Node x={1350} y={70} w={220} h={130} shape="store" tag="D2" title="Served" sub={["model + card", "2014 cohort"]} start={32} />
    <Edge pts={[[272, 135], [328, 135]]} start={12} dur={8} />
    <Edge pts={[[622, 135], [678, 135]]} start={20} dur={8} />
    <Edge pts={[[932, 135], [988, 135]]} start={28} dur={8} />
    <Edge pts={[[1302, 135], [1348, 135]]} start={36} dur={8} />
    <Txt x={475} y={232} size={18} color={C.red} anchor="middle" start={40} weight={600}>rule: nothing after the cutoff day</Txt>
    <Txt x={1145} y={232} size={18} color={C.red} anchor="middle" start={42} weight={600}>rule: a student never spans two folds</Txt>

    <Node x={40} y={330} w={250} h={340} shape="external" title="Mentor" sub={["reads the chart,", "decides whom", "to invite"]} start={46} />
    <Node x={990} y={330} w={310} h={130} shape="round" tone="blue" tag="3.0" title="Score and tier"
      sub={["calibrated estimate → tier", "sorted for the mentor"]} start={50} />
    <Node x={990} y={540} w={310} h={130} shape="round" tone="blue" tag="4.0" title="Explain and what-if"
      sub={["SHAP reasons in plain words", "edit actionable inputs only"]} start={58} />
    <Edge pts={[[1440, 202], [1440, 395], [1302, 395]]} start={56} dur={16} label="model, cohort" at={[1428, 300]} anchor="end" />
    <Edge pts={[[1500, 202], [1500, 605], [1302, 605]]} start={62} dur={18} />
    <Edge pts={[[988, 395], [292, 395]]} start={70} label="ranked chart with reasons" at={[640, 383]} />
    <Edge pts={[[292, 585], [988, 585]]} start={76} label="what-if edits" at={[640, 573]} />
    <Edge pts={[[988, 630], [292, 630]]} start={82} label="reasons, scenario estimate" at={[640, 658]} />

    <Edge pts={[[1145, 672], [1145, 712]]} start={90} dur={8} color={C.blue} width={3} />
    <g>
      <circle cx={1145} cy={738} r={24} fill={C.yellow} stroke={C.ink} strokeWidth={2.5} />
      <text x={1145} y={747} fontFamily={FONT} fontSize={26} fontWeight={800} textAnchor="middle" fill={C.ink}>A</text>
    </g>
    <Txt x={1182} y={745} size={20} color={C.ink2} start={94}>reasons seed the check-in (level 1, check-in side)</Txt>
  </Canvas>
);

export const DFD1B = {w: 1600, h: 870};
const Y = (v: number) => v + 30;

// Level 1, check-in side.
export const Dfd1b: React.FC<{bg?: string}> = ({bg}) => (
  <Canvas w={DFD1B.w} h={DFD1B.h} bg={bg}>
    <Node x={30} y={Y(40)} w={220} h={560} shape="external" title="Mentor" start={0} />
    <Node x={1350} y={Y(250)} w={220} h={350} shape="external" title="Student" start={4} />
    <Node x={330} y={Y(40)} w={360} h={120} shape="round" tone="wash" tag="5.0" title="Invite and consent"
      sub={["explains what is asked and kept"]} subSize={20} start={10} />
    <Node x={900} y={Y(40)} w={360} h={110} shape="external" title="Local LLM" sub={["Ollama · qwen2.5 1.5B"]} start={14} />
    <Node x={900} y={Y(250)} w={360} h={140} shape="round" tone="yellow" tag="6.0" title="Conduct check-in"
      sub={["seeded areas first · ≤ 12 questions", "LLM assesses each answer"]} subSize={20} start={20} />
    <Node x={900} y={Y(450)} w={360} h={140} shape="round" tone="red" tag="7.0" title="Safety screen"
      sub={["fixed phrase rules on every answer,", "then the LLM screen; stops on 'clear'"]} subSize={20} start={26} />
    <Node x={330} y={Y(450)} w={360} h={140} shape="round" tone="green" tag="8.0" title="Ground and report"
      sub={["each quote checked verbatim;", "student summary, mentor report"]} subSize={20} start={32} />
    <Node x={330} y={Y(700)} w={360} h={100} shape="store" tag="D3" title="Check-in store" sub={["SQLite"]} start={38} />
    <Node x={1350} y={Y(700)} w={220} h={100} shape="external" title="Speech-to-text" sub={["local by default"]} subSize={19} start={42} />

    {/* connector A: reasons from the academic side */}
    <g>
      <circle cx={510} cy={Y(320)} r={26} fill={C.yellow} stroke={C.ink} strokeWidth={2.5} />
      <text x={510} y={Y(330)} fontFamily={FONT} fontSize={28} fontWeight={800} textAnchor="middle" fill={C.ink}>A</text>
    </g>
    <Txt x={510} y={Y(376)} size={18} anchor="middle" start={46}>reasons from 4.0</Txt>
    <Edge pts={[[538, Y(320)], [898, Y(320)]]} color={C.blue} width={3} start={48} label="reasons choose the first areas"
      at={[718, Y(308)]} labelColor={C.blue} />

    <Edge pts={[[252, Y(100)], [328, Y(100)]]} start={52} dur={10} label="invite" at={[290, Y(88)]} labelSize={17} />
    <Edge pts={[[510, Y(38)], [510, 18], [1460, 18], [1460, Y(248)]]} tail start={56} dur={24}
      label="invitation · consent" at={[1300, 40]} labelSize={18} anchor="middle" />
    <Edge pts={[[1040, Y(248)], [1040, Y(152)]]} start={64} dur={10} label={["answer +", "fixed prompt"]} at={[1028, Y(196)]} anchor="end" labelSize={18} />
    <Edge pts={[[1120, Y(152)], [1120, Y(248)]]} start={68} dur={10} label={["assessment", "JSON"]} at={[1132, Y(196)]} anchor="start" labelSize={18} />
    <Edge pts={[[1262, Y(300)], [1348, Y(300)]]} start={72} dur={10} label="questions" at={[1305, Y(288)]} labelSize={17} />
    <Edge pts={[[1348, Y(500)], [1262, Y(500)]]} start={76} dur={10} label="answer" at={[1305, Y(488)]} labelSize={17} />
    <Edge pts={[[1262, Y(560)], [1348, Y(560)]]} start={80} dur={10} color={C.red} label="helpline" at={[1305, Y(586)]}
      labelSize={17} labelColor={C.red} />
    <Edge pts={[[1080, Y(448)], [1080, Y(392)]]} start={84} dur={8} label="safe answer" at={[1092, Y(426)]} anchor="start" labelSize={18} />
    <Edge pts={[[950, Y(392)], [950, Y(420)], [600, Y(420)], [600, Y(448)]]} start={88} dur={16}
      label="observations with their quotes" at={[775, Y(412)]} labelSize={18} />
    <Edge pts={[[898, Y(520)], [692, Y(520)]]} start={92} dur={10} color={C.red} label="safety stop" at={[795, Y(508)]}
      labelColor={C.red} labelSize={18} />
    <Edge pts={[[328, Y(520)], [252, Y(520)]]} start={96} dur={10} label="report" at={[290, Y(508)]} labelSize={17} />
    <Txt x={290} y={Y(552)} size={15} anchor="middle" color={C.red} start={98} weight={600}>or urgent</Txt>
    <Txt x={290} y={Y(570)} size={15} anchor="middle" color={C.red} start={98} weight={600}>note</Txt>
    <Edge pts={[[510, Y(592)], [510, Y(698)]]} start={100} dur={10} label="saves" at={[522, Y(650)]} anchor="start" labelSize={18} />
    <Edge pts={[[640, Y(592)], [640, Y(660)], [1380, Y(660)], [1380, Y(602)]]} start={104} dur={22}
      label="own summary first; the student chooses whether to share" at={[1000, Y(650)]} labelSize={18} />
    <Edge pts={[[1430, Y(602)], [1430, Y(698)]]} start={112} dur={10} label="audio" at={[1442, Y(656)]} anchor="start" labelSize={17} />
    <Edge pts={[[1520, Y(698)], [1520, Y(602)]]} start={116} dur={10} label="text" at={[1532, Y(656)]} anchor="start" labelSize={17} />
  </Canvas>
);
