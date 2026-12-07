import React from "react";
import {C} from "../theme";
import {Canvas, Edge, Node, Txt} from "../kit/diagram";

export const ARCH = {w: 1600, h: 1050};

// System architecture: users, web app, API, the two engines with a one-way boundary, data and runtimes.
export const Architecture: React.FC<{bg?: string}> = ({bg}) => (
  <Canvas w={ARCH.w} h={ARCH.h} bg={bg}>
    {/* people */}
    <Node x={230} y={24} w={320} h={96} title="Mentor" sub={["browser on a desktop"]} shape="external" start={0} />
    <Node x={1050} y={24} w={320} h={96} title="Student" sub={["browser or phone"]} shape="external" start={6} />
    <Edge pts={[[390, 130], [390, 168]]} tail start={14} dur={10} />
    <Edge pts={[[1210, 130], [1210, 168]]} tail start={16} dur={10} />

    {/* web app */}
    <Node x={60} y={170} w={1480} h={150} tone="wash" tag="frontend/  ·  React + TypeScript, built with Vite"
      title="Web application" start={18}
      sub={["Mentor: cohort chart · student view · what-if · reports · about the model",
        "Student: invitation · consent · check-in by text or voice · own summary · choice to share"]} />
    <Edge pts={[[800, 322], [800, 374]]} tail start={34} dur={10} label="JSON over HTTP" at={[818, 354]} anchor="start" />

    {/* API */}
    <Node x={60} y={376} w={1480} h={104} tone="ink" tag="src/api  ·  FastAPI, also serves the built front end"
      title="API service, 20 routes" start={36}
      sub={["/api/mentor/*  ·  /api/students/* + what-if  ·  /api/invites/*  ·  /api/checkins/* + transcribe  ·  /api/model-card  ·  /api/health"]}
      subSize={20} />
    <Edge pts={[[330, 482], [330, 538]]} tail start={50} dur={10} />
    <Edge pts={[[990, 482], [990, 538]]} tail start={52} dur={10} />
    <Edge pts={[[1415, 482], [1415, 538]]} tail start={54} dur={10} />

    {/* engines */}
    <Node x={60} y={540} w={540} h={262} tone="blue" tag="src/academic" title="Academic engine" start={56}
      sub={["Saved model per checkpoint, no fitting at start-up", "Calibrated estimate → supportive tier",
        "SHAP reasons written as plain facts", "What-if on actionable inputs only"]} />
    <Node x={740} y={540} w={500} h={262} tone="yellow" tag="src/checkin" title="Check-in engine" start={62}
      sub={["Seeding: reasons → areas asked first", "State machine: ask · follow up · close",
        "Safety: fixed rules, then LLM screen", "Grounding: each quote checked verbatim",
        "Student summary · mentor report"]} />
    <Node x={1290} y={540} w={250} h={262} tone="ywash" tag="src/speech" title="Speech to text" start={68}
      sub={["faster-whisper, local", "Sarvam · Groq opt-in", "only the words", "are used"]} subSize={20} />
    <Edge pts={[[1288, 660], [1242, 660]]} start={76} dur={8} />

    {/* one-way boundary */}
    <Txt x={670} y={532} size={17} color={C.red} weight={800} anchor="middle" start={80}>ONE-WAY</Txt>
    <Edge pts={[[670, 540], [670, 806]]} color={C.red} dashed head={false} start={80} dur={16} width={2} />
    <Edge pts={[[602, 610], [738, 610]]} color={C.blue} width={3} start={90} dur={12}
      label="reasons" at={[670, 598]} labelColor={C.blue} labelSize={18} labelBg={C.surface} />
    <Edge pts={[[738, 720], [602, 720]]} color={C.red} dashed head={false} start={96} dur={12} />
    <g>
      <circle cx={670} cy={720} r={13} fill={C.surface} stroke={C.red} strokeWidth={2.5} />
      <path d="M 663 713 L 677 727 M 677 713 L 663 727" stroke={C.red} strokeWidth={2.5} />
    </g>
    <rect x={606} y={740} width={128} height={46} fill={C.surface} opacity={1} />
    <Txt x={670} y={758} size={17} color={C.red} anchor="middle" start={104} weight={600}>answers never</Txt>
    <Txt x={670} y={779} size={17} color={C.red} anchor="middle" start={104} weight={600}>reach the score</Txt>

    {/* data and runtimes */}
    <Node x={60} y={870} w={290} h={150} tone="wash" dashed tag="src/data · src/models" title="Research pipeline"
      start={110} sub={["OULAD → checkpoint features", "144 Colab + 24 local runs", "offline, run once"]} subSize={20} />
    <Edge pts={[[352, 945], [398, 945]]} start={118} dur={8} />
    <Node x={400} y={870} w={340} h={150} shape="store" tag="D2" title="Served models" start={114}
      sub={["model.joblib · model card", "2014 students, held out"]} subSize={20} />
    <Node x={790} y={870} w={330} h={150} shape="store" tag="D3" title="Check-in store" start={118}
      sub={["SQLite: invites, check-ins,", "reports, follow-ups"]} subSize={20} />
    <Node x={1170} y={870} w={370} h={150} tone="ink" tag="Ollama · localhost:11434" title="Local language model"
      start={122} sub={["qwen2.5 1.5B (default) · qwen3 4B", "CPU only; nothing leaves the laptop"]} subSize={20} />
    <Edge pts={[[520, 868], [520, 804]]} start={128} dur={10} label="loads" at={[534, 842]} anchor="start" />
    <Edge pts={[[900, 804], [900, 868]]} start={130} dur={10} label="saves" at={[912, 842]} anchor="start" />
    <Edge pts={[[1200, 804], [1200, 868]]} tail start={132} dur={10} label="one answer → JSON" at={[1214, 842]} anchor="start" />
  </Canvas>
);
