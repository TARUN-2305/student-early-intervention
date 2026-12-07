import React from "react";
import {interpolate} from "remotion";
import {C, FONT} from "../theme";
import {Board, Canvas, Txt, useLocalFrame, useP} from "../kit/diagram";

export const TL = {w: 1600, h: 620};

const X0 = 190;
const X1 = 1500;
const DAYS = 260;
export const dayX = (d: number) => X0 + (d / DAYS) * (X1 - X0);
const TRACK_Y = 300;

// deterministic pseudo-random events along the course
const rand = (i: number) => {
  const x = Math.sin(i * 12.9898 + 78.233) * 43758.5453;
  return x - Math.floor(x);
};
const CLICKS = Array.from({length: 120}, (_, i) => ({d: rand(i) * DAYS, row: Math.floor(rand(i + 500) * 3)}));
const SUBMITS = [19, 47, 82, 117, 152, 187, 222, 245];

// The course as a railway line. Checkpoints are stations; at a checkpoint only the track already travelled counts.
export const Timeline: React.FC<{bg?: string; cutoff?: number; train?: boolean}> = ({bg, cutoff = 56, train = false}) => {
  const track = useP(0, 30);
  const shade = useP(70, 20);
  const frame = useLocalFrame();
  const cut = dayX(cutoff);
  const trainX = train ? interpolate(frame, [20, 75], [X0, cut], {extrapolateLeft: "clamp", extrapolateRight: "clamp"}) : null;
  const trackEnd = X0 + (X1 - X0) * track;
  return (
    <Canvas w={TL.w} h={TL.h} bg={bg}>
      {/* rails and sleepers */}
      {Array.from({length: Math.floor((trackEnd - X0) / 18)}, (_, i) => (
        <line key={i} x1={X0 + i * 18} y1={TRACK_Y - 11} x2={X0 + i * 18} y2={TRACK_Y + 11} stroke={C.ink3} strokeWidth={3} />
      ))}
      <line x1={X0} y1={TRACK_Y - 6} x2={trackEnd} y2={TRACK_Y - 6} stroke={C.ink} strokeWidth={3} />
      <line x1={X0} y1={TRACK_Y + 6} x2={trackEnd} y2={TRACK_Y + 6} stroke={C.ink} strokeWidth={3} />

      {/* events: VLE clicks above, submissions below */}
      {CLICKS.map((e, i) => {
        const after = e.d > cutoff;
        const o = useP(10 + (e.d / DAYS) * 30, 8) * (after ? 1 - 0.78 * shade : 1);
        return <circle key={i} cx={dayX(e.d)} cy={TRACK_Y - 46 - e.row * 22} r={5} fill={C.ink3} opacity={o} />;
      })}
      {SUBMITS.map((d, i) => {
        const after = d > cutoff;
        const o = useP(14 + (d / DAYS) * 30, 8) * (after ? 1 - 0.78 * shade : 1);
        return <rect key={i} x={dayX(d) - 9} y={TRACK_Y + 34} width={18} height={18} fill={C.blue} opacity={o} rx={2} />;
      })}
      <Txt x={X0 - 14} y={TRACK_Y - 64} size={19} anchor="end" start={30}>clicks</Txt>
      <Txt x={X0 - 14} y={TRACK_Y + 50} size={19} anchor="end" start={30}>assessments</Txt>

      {/* stations */}
      {[0, 28, 56, 84].map((d, i) => (
        <g key={d}>
          <circle cx={dayX(d)} cy={TRACK_Y} r={13} fill={d === cutoff ? C.yellow : C.surface} stroke={C.ink} strokeWidth={4}
            opacity={useP(18 + i * 6, 10)} />
          {d > 0 ? <Board x={dayX(d)} y={140} text={`Day ${d}`} size={26} start={22 + i * 6} anchor="middle" /> : null}
          {d > 0 ? <line x1={dayX(d)} y1={181} x2={dayX(d)} y2={TRACK_Y - 14} stroke={C.ink} strokeWidth={2.5} opacity={useP(22 + i * 6, 10)} /> : null}
        </g>
      ))}
      <Txt x={dayX(28)} y={122} size={18} anchor="middle" start={40}>11% of the course</Txt>
      <Txt x={dayX(56)} y={122} size={18} anchor="middle" start={42}>22%</Txt>
      <Txt x={dayX(84)} y={122} size={18} anchor="middle" start={44}>33%</Txt>
      <circle cx={X1} cy={TRACK_Y} r={13} fill={C.ink} opacity={track} />
      <Board x={X1} y={140} text="Course ends" size={26} start={48} anchor="middle" tone="ink" />
      <Txt x={X1} y={122} size={18} anchor="middle" start={50}>day 234–269</Txt>

      {/* cutoff */}
      <g opacity={shade}>
        <rect x={X0} y={TRACK_Y + 86} width={cut - X0} height={64} fill={C.blueWash} stroke={C.blue} strokeWidth={2} rx={4} />
        <text x={(X0 + cut) / 2} y={TRACK_Y + 126} fill={C.blue} fontFamily={FONT} fontSize={22} fontWeight={700} textAnchor="middle">used</text>
        <rect x={cut} y={TRACK_Y + 86} width={X1 - cut} height={64} fill={C.ruleSoft} stroke={C.ink3} strokeWidth={1.5} strokeDasharray="7 6" rx={4} />
        <text x={(cut + X1) / 2} y={TRACK_Y + 126} fill={C.ink3} fontFamily={FONT} fontSize={22} fontWeight={600} textAnchor="middle">
          not yet happened at day {cutoff}: never used for this estimate
        </text>
        <line x1={cut} y1={196} x2={cut} y2={TRACK_Y + 170} stroke={C.red} strokeWidth={3} strokeDasharray="10 7" />
        <text x={cut + 12} y={TRACK_Y + 196} fill={C.red} fontFamily={FONT} fontSize={21} fontWeight={700}>cutoff</text>
      </g>
      <Txt x={X0} y={TRACK_Y + 240} size={22} color={C.ink} start={96} weight={600}>
        One row per student and course: profile, assessment history and activity up to the cutoff day. Target: fail or withdraw (40–44%).
      </Txt>
      <Txt x={X0} y={TRACK_Y + 274} size={20} start={104}>
        Splits keep each student in one fold; the holdout trains on 2013 and tests on 2014.
      </Txt>

      {trainX !== null ? (
        <g transform={`translate(${trainX} ${TRACK_Y - 34})`}>
          <rect x={-46} y={0} width={92} height={26} rx={5} fill={C.yellow} stroke={C.ink} strokeWidth={2.5} />
          <rect x={-36} y={5} width={14} height={10} fill={C.ink} />
          <rect x={-14} y={5} width={14} height={10} fill={C.ink} />
          <rect x={8} y={5} width={14} height={10} fill={C.ink} />
        </g>
      ) : null}
    </Canvas>
  );
};
