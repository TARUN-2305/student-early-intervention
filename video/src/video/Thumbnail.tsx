import React from "react";
import {AbsoluteFill, Img, staticFile} from "remotion";
import {C, FONT, MONO} from "../theme";

// YouTube thumbnail, 1280x720. Large type that still reads at 320 px wide; the real app on the right.
export const Thumbnail: React.FC = () => (
  <AbsoluteFill style={{background: C.ground, overflow: "hidden"}}>
    {/* the app, in a browser window, bleeding off the right edge */}
    <div style={{position: "absolute", left: 640, top: 96, width: 820, height: 512, borderRadius: 14, overflow: "hidden",
      background: C.surface, boxShadow: "0 20px 50px rgba(22,24,29,0.28), 0 0 0 2px rgba(22,24,29,0.15)", transform: "rotate(-2deg)"}}>
      <div style={{height: 30, background: "#e9eae4", display: "flex", alignItems: "center", gap: 7, padding: "0 12px"}}>
        {["#c8102e", "#f5c518", "#2f6b3f"].map((c) => <div key={c} style={{width: 10, height: 10, borderRadius: 5, background: c}} />)}
        <div style={{marginLeft: 12, fontFamily: MONO, fontSize: 13, color: C.ink2}}>localhost:8000/mentor</div>
      </div>
      <Img src={staticFile("shots/cohort-urgent.png")} style={{width: 1060, display: "block", marginLeft: -60, marginTop: -6}} />
    </div>

    {/* headline */}
    <div style={{position: "absolute", left: 56, top: 64, width: 640}}>
      <div style={{display: "inline-block", background: C.ink, color: "#fff", fontFamily: FONT, fontWeight: 800, fontSize: 26,
        letterSpacing: "0.06em", padding: "4px 14px", borderRadius: 3, fontVariationSettings: "'wdth' 78"}}>PROJECT DEMO</div>
      <div style={{fontFamily: FONT, fontWeight: 800, fontSize: 128, lineHeight: 0.92, color: C.ink, marginTop: 22,
        fontVariationSettings: "'wdth' 76", letterSpacing: "-0.01em"}}>FLAG EARLY,<br />THEN ASK.</div>
      <div style={{fontFamily: FONT, fontWeight: 600, fontSize: 40, lineHeight: 1.15, color: C.ink2, marginTop: 22, width: 560}}>
        Student early warning with a private AI check-in</div>
    </div>

    {/* the four steps as station boards */}
    <div style={{position: "absolute", left: 56, bottom: 52, display: "flex", gap: 12}}>
      {["Flag", "Explain", "Talk", "Plan"].map((s, i) => (
        <div key={s} style={{background: i === 3 ? C.blue : C.yellow, color: i === 3 ? "#fff" : C.ink,
          border: `3px solid ${i === 3 ? C.blue : C.ink}`, borderRadius: 4, padding: "6px 18px", fontFamily: FONT, fontWeight: 800,
          fontSize: 34, letterSpacing: "0.05em", fontVariationSettings: "'wdth' 78", textTransform: "uppercase"}}>{s}</div>
      ))}
    </div>
  </AbsoluteFill>
);
