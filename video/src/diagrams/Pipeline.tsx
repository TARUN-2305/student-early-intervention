import React from "react";
import {C} from "../theme";
import {Canvas, Edge, Node, ToneKey} from "../kit/diagram";

export const PIPE = {w: 1600, h: 560};

const STEPS: {title: string; sub: string[]; tone: ToneKey}[] = [
  {title: "OULAD tables", sub: ["32,593 registrations", "22 presentations, 2013–14"], tone: "paper"},
  {title: "Point-in-time features", sub: ["day 28 · 56 · 84", "nothing after the cutoff"], tone: "wash"},
  {title: "Feature sets A–E", sub: ["profile, + assessments, + VLE", "E: no protected attributes"], tone: "wash"},
  {title: "Four model families", sub: ["logistic regression · random", "forest · XGBoost · LightGBM"], tone: "blue"},
  {title: "Validation", sub: ["grouped 5-fold CV (by student)", "train 2013 → test 2014"], tone: "blue"},
  {title: "Calibrate + threshold", sub: ["isotonic regression", "missing a student costs 3×"], tone: "blue"},
  {title: "Fairness audit", sub: ["pooled over all folds", "gaps with bootstrap 95% CI"], tone: "red"},
  {title: "Model card + saved model", sub: ["simplest model within 0.01", "of the best is served"], tone: "ink"},
];

export const Pipeline: React.FC<{bg?: string}> = ({bg}) => {
  const xs = [50, 440, 830, 1220];
  return (
    <Canvas w={PIPE.w} h={PIPE.h} bg={bg}>
      {STEPS.map((s, i) => {
        const row = i < 4 ? 0 : 1;
        const col = row === 0 ? i : 7 - i;
        const x = xs[col];
        const y = row === 0 ? 50 : 330;
        return (
          <Node key={s.title} x={x} y={y} w={330} h={170} title={s.title} sub={s.sub} tone={s.tone} start={i * 10}
            tag={`step ${i + 1}`} titleSize={28} subSize={21} />
        );
      })}
      {[0, 1, 2].map((i) => (
        <Edge key={`a${i}`} pts={[[xs[i] + 332, 135], [xs[i + 1] - 2, 135]]} start={i * 10 + 6} dur={8} width={3} color={C.ink2} />
      ))}
      <Edge pts={[[1385, 222], [1385, 328]]} start={36} dur={10} width={3} color={C.ink2} />
      {[3, 2, 1].map((c, k) => (
        <Edge key={`b${c}`} pts={[[xs[c] - 2, 415], [xs[c - 1] + 332, 415]]} start={46 + k * 10} dur={8} width={3} color={C.ink2} />
      ))}
    </Canvas>
  );
};
