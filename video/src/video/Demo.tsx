import React from "react";
import {AbsoluteFill, Html5Audio, interpolate, Sequence, staticFile, useCurrentFrame} from "remotion";
import {C} from "../theme";
import {Chrome, TL} from "./Frame";
import * as S from "./Scenes";

const SCENES: Record<string, React.FC> = {
  title: S.TitleScene, problem: S.ProblemScene, flow: S.FlowScene, literature: S.LiteratureScene, data: S.DataScene,
  models: S.ModelsScene, fairness: S.FairnessScene, architecture: S.ArchitectureScene, mentor: S.MentorScene,
  student: S.StudentScene, report: S.ReportScene, safety: S.SafetyScene, evaluation: S.EvaluationScene,
  resources: S.ResourcesScene, close: S.CloseScene,
};

const Fade: React.FC<{dur: number; children: React.ReactNode}> = ({dur, children}) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [0, 10, dur - 10, dur], [0, 1, 1, 0], {extrapolateLeft: "clamp", extrapolateRight: "clamp"});
  return <AbsoluteFill style={{opacity: o}}>{children}</AbsoluteFill>;
};

export const Demo: React.FC = () => (
  <AbsoluteFill style={{background: C.ground}}>
    {TL.scenes.map((s) => {
      const Scene = SCENES[s.id];
      return (
        <Sequence key={s.id} from={s.from} durationInFrames={s.dur} name={s.id}>
          <Fade dur={s.dur}><Scene /></Fade>
          <Sequence from={s.audioFrom} name={`${s.id} narration`}>
            <Html5Audio src={staticFile(`audio/${s.id}.wav`)} volume={0.85} />
          </Sequence>
        </Sequence>
      );
    })}
    <Chrome />
  </AbsoluteFill>
);
