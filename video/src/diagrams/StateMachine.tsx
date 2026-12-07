import React from "react";
import {C, FONT} from "../theme";
import {Canvas, Edge, Node, Txt, useP} from "../kit/diagram";

export const SM = {w: 1600, h: 800};

// The check-in as a state machine: seeded areas, at most one follow-up per area, safety on every answer.
export const StateMachine: React.FC<{bg?: string}> = ({bg}) => {
  const s = useP(0, 10);
  const diamond = useP(118, 14);
  return (
    <Canvas w={SM.w} h={SM.h} bg={bg}>
      <circle cx={46} cy={180} r={16} fill={C.ink} opacity={s} />
      <Node x={90} y={130} w={170} h={100} shape="round" title="Invited" sub={["by the mentor"]} start={4} titleSize={27} subSize={19} />
      <Node x={310} y={130} w={190} h={100} shape="round" tone="wash" title="Consent" sub={["what is asked, kept"]} start={10} titleSize={27} subSize={19} />
      <Node x={550} y={130} w={250} h={100} shape="round" tone="wash" title="Opening" sub={["flagged facts, plain words"]} start={16} titleSize={27} subSize={19} />
      <Node x={850} y={130} w={200} h={100} shape="round" tone="yellow" title="Ask" sub={["one area at a time"]} start={22} titleSize={27} subSize={19} />
      <Node x={1100} y={130} w={210} h={100} shape="round" tone="red" title="Safety check" sub={["rules, then screen"]} start={28} titleSize={27} subSize={19} />
      <Node x={1360} y={130} w={210} h={100} shape="round" tone="yellow" title="Assess" sub={["summary + quote"]} start={34} titleSize={27} subSize={19} />

      <Edge pts={[[64, 180], [88, 180]]} start={6} dur={6} />
      <Edge pts={[[262, 180], [308, 180]]} start={12} dur={8} label="opens" at={[285, 168]} labelSize={16} />
      <Edge pts={[[502, 180], [548, 180]]} start={18} dur={8} label="agrees" at={[525, 168]} labelSize={16} />
      <Edge pts={[[802, 180], [848, 180]]} start={24} dur={8} />
      <Edge pts={[[1052, 180], [1098, 180]]} start={30} dur={8} label="answer" at={[1075, 168]} labelSize={16} />
      <Edge pts={[[1312, 180], [1358, 180]]} start={36} dur={8} label="safe" at={[1335, 168]} labelSize={16} />

      {/* loops back to Ask */}
      <Edge pts={[[1530, 128], [1530, 52], [895, 52], [895, 128]]} start={44} dur={20} color={C.yellowEdge}
        label="needs a follow-up (at most one per area)" at={[1212, 42]} labelSize={19} labelColor={C.ink} />
      <Edge pts={[[1420, 128], [1420, 100], [1000, 100], [1000, 128]]} start={52} dur={20} color={C.yellowEdge}
        label="next area, in seeded order" at={[1210, 92]} labelSize={19} labelColor={C.ink} />
      <Txt x={675} y={262} size={18} color={C.blue} anchor="middle" start={40} weight={600}>areas the reasons point to go first;</Txt>
      <Txt x={675} y={284} size={18} color={C.blue} anchor="middle" start={40} weight={600}>wellbeing is never the opening topic</Txt>

      {/* safety stop */}
      <Edge pts={[[1205, 232], [1205, 420]]} start={62} dur={12} color={C.red} width={3}
        label={["rule match, or", "screen says 'clear'"]} at={[1192, 330]} anchor="end" labelColor={C.red} labelSize={19} />
      <Node x={980} y={422} w={350} h={120} shape="round" tone="red" title="Stopped"
        sub={["helpline 14416 shown to the student,", "urgent note pinned for the mentor"]} subSize={19} start={70} titleSize={28} />

      {/* close */}
      <Edge pts={[[1500, 232], [1500, 600]]} start={80} dur={14}
        label={["all areas done", "or 12 questions"]} at={[1488, 420]} anchor="end" labelSize={19} />
      <Node x={1330} y={602} w={240} h={110} shape="round" tone="green" title="Close" sub={["thank, no advice", "or diagnosis"]} subSize={19} start={92} titleSize={27} />
      <Edge pts={[[1328, 657], [1182, 657]]} start={100} dur={10} />
      <Node x={900} y={602} w={280} h={110} shape="round" tone="green" title="Student summary" sub={["read by the student first"]} subSize={19} start={106} titleSize={27} />
      <Edge pts={[[898, 657], [802, 657]]} start={114} dur={8} />
      <g opacity={diamond}>
        <polygon points="740,597 800,657 740,717 680,657" fill={C.surface} stroke={C.ink2} strokeWidth={2.5} />
        <text x={740} y={665} fontFamily={FONT} fontSize={21} fontWeight={700} textAnchor="middle" fill={C.ink}>share?</text>
      </g>
      <Edge pts={[[678, 657], [522, 657]]} start={124} dur={10} label="yes" at={[600, 645]} labelSize={18} />
      <Node x={220} y={602} w={300} h={110} shape="round" tone="blue" title="Mentor report" sub={["every claim with its quote"]} subSize={19} start={130} titleSize={27} />
      <Edge pts={[[740, 719], [740, 760], [610, 760]]} start={128} dur={10} label="no: stays private" at={[604, 766]} anchor="end" labelSize={18} />
      <Edge pts={[[218, 657], [70, 657], [70, 560]]} start={138} dur={10} />
      <Txt x={40} y={548} size={19} anchor="start" color={C.blue} start={142} weight={650}>follow-up action recorded</Txt>
    </Canvas>
  );
};
