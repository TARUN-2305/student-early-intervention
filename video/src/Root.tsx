import "./fonts";
import React from "react";
import {Composition} from "remotion";
import {StillCompositions} from "./Stills";
import {Demo} from "./video/Demo";
import {TL} from "./video/Frame";

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="Demo" component={Demo} width={1920} height={1080} fps={TL.fps} durationInFrames={TL.total} />
    <StillCompositions />
  </>
);
