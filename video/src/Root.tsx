import "./fonts";
import React from "react";
import {Composition} from "remotion";
import {StillCompositions} from "./Stills";
import {Demo} from "./video/Demo";
import {Thumbnail} from "./video/Thumbnail";
import {TL} from "./video/Frame";

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="Demo" component={Demo} width={1920} height={1080} fps={TL.fps} durationInFrames={TL.total} />
    <Composition id="thumbnail" component={Thumbnail} width={1280} height={720} fps={30} durationInFrames={1} />
    <StillCompositions />
  </>
);
