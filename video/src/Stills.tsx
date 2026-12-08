import React from "react";
import {AbsoluteFill, Composition} from "remotion";
import {StillCtx} from "./kit/diagram";
import {ARCH, Architecture} from "./diagrams/Architecture";
import {DFD0, DFD1A, DFD1B, Dfd0, Dfd1a, Dfd1b} from "./diagrams/Dfd";
import {SEQ, Sequence} from "./diagrams/Sequence";
import {SM, StateMachine} from "./diagrams/StateMachine";
import {TL, Timeline} from "./diagrams/Timeline";
import {PIPE, Pipeline} from "./diagrams/Pipeline";
import {VENN, LitVenn} from "./diagrams/LitVenn";
import {ORG, Org} from "./diagrams/Org";
import {ITL, InternshipTimeline} from "./diagrams/InternshipTimeline";

// Every diagram as a one-frame, fully drawn still on white, for the report and the slides.
export const STILLS: {id: string; size: {w: number; h: number}; El: React.FC<{bg?: string}>}[] = [
  {id: "fig-architecture", size: ARCH, El: Architecture},
  {id: "fig-dfd0", size: DFD0, El: Dfd0},
  {id: "fig-dfd1-academic", size: DFD1A, El: Dfd1a},
  {id: "fig-dfd1-checkin", size: DFD1B, El: Dfd1b},
  {id: "fig-sequence", size: SEQ, El: Sequence},
  {id: "fig-state-machine", size: SM, El: StateMachine},
  {id: "fig-timeline", size: TL, El: Timeline},
  {id: "fig-pipeline", size: PIPE, El: Pipeline},
  {id: "fig-lit-venn", size: VENN, El: LitVenn},
  {id: "fig-org", size: ORG, El: Org},
  {id: "fig-internship-timeline", size: ITL, El: InternshipTimeline},
];

export const StillCompositions: React.FC = () => (
  <>
    {STILLS.map(({id, size, El}) => (
      <Composition key={id} id={id} width={size.w} height={size.h} fps={30} durationInFrames={1}
        component={() => (
          <StillCtx.Provider value={true}>
            <AbsoluteFill style={{background: "#ffffff"}}>
              <El bg="#ffffff" />
            </AbsoluteFill>
          </StillCtx.Provider>
        )} />
    ))}
  </>
);
