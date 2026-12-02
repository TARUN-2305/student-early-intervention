import { useEffect, useRef, useState } from "react";
import { api, type CheckinView, type Turn } from "../api";
import { Link, navigate } from "../router";
import { ErrorNote, IconCheck, IconLock, IconMic, IconPhone, IconSend, IconStop, Loading, useAsync } from "../components/ui";

const MAX_SECONDS = 120;

export function CheckinPage({ checkinId }: { checkinId: string }) {
  const c = useAsync(() => api.checkin(checkinId), [checkinId]);
  const [view, setView] = useState<CheckinView | null>(null);
  const [text, setText] = useState("");
  const [source, setSource] = useState<"text" | "voice">("text");
  const [pending, setPending] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);

  useEffect(() => { if (c.data) setView(c.data); }, [c.data]);
  // The composer is sticky at the bottom, so scroll the whole page down: scrolling only to the last
  // turn would leave the newest question hidden behind the composer.
  useEffect(() => {
    if (!view) return;
    window.scrollTo({ top: document.documentElement.scrollHeight });
  }, [view?.turns.length, pending]);

  if (c.error) return <div className="page-narrow"><ErrorNote message={c.error} retry={c.reload} /></div>;
  if (!view) return <div className="page-narrow"><Loading what="your check-in" /></div>;

  const send = () => {
    const answer = text.trim();
    if (!answer || pending) return;
    setPending(answer); setText(""); setError(null);
    api.answer(checkinId, answer, source).then((v) => { setView(v); setSource("text"); },
      (e: Error) => { setError(e.message); setText(answer); })
      .finally(() => { setPending(null); setTimeout(() => inputRef.current?.focus(), 0); });
  };

  const active = view.status === "active";
  return (
    <div className="page-narrow" style={{ paddingBottom: 0 }}>
      <div className="headrow" style={{ justifyContent: "space-between" }}>
        <h1>Check-in</h1>
        <span className="progress" aria-live="polite">
          {active ? `Question ${view.questions_asked} of up to ${view.max_questions}` : view.status === "stopped_safety" ? "Paused" : "Finished"}
        </span>
      </div>
      <p className="note" style={{ marginBottom: 24, display: "flex", gap: 6, alignItems: "center" }}>
        <IconLock />Private until you choose to share it. You can skip any question.
      </p>

      <div className="convo" aria-live="polite">
        {view.turns.map((t) => <TurnView key={t.index} t={t} />)}
        {pending && (
          <>
            <div className="turn student"><div className="who">You</div><p>{pending}</p></div>
            <div className="waiting" role="status">
              <span>Reading your answer… this takes around ten seconds on this laptop.</span>
              <span className="runner" aria-hidden="true" />
            </div>
          </>
        )}
      </div>

      {active ? (
        <div className="composer">
          {error && <p className="error">{error}</p>}
          <label htmlFor="answer" className="sr-only">Your answer</label>
          <div className="row">
            <textarea id="answer" ref={inputRef} rows={2} value={text} disabled={!!pending} autoFocus
              placeholder="Type your answer, or use the microphone"
              onChange={(e) => setText(e.target.value)}
              onKeyDown={(e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); send(); } }} />
            <button className="btn" onClick={send} disabled={!text.trim() || !!pending}><IconSend />Send</button>
          </div>
          <Recorder checkinId={checkinId} disabled={!!pending}
            onText={(t) => { setText((cur) => (cur ? `${cur} ${t}` : t)); setSource("voice"); inputRef.current?.focus(); }} />
        </div>
      ) : (
        <div className="composer">
          <button className="btn" onClick={() => navigate(`/checkin/${checkinId}/summary`)}>
            <IconCheck />See your summary
          </button>
        </div>
      )}
    </div>
  );
}

function TurnView({ t }: { t: Turn }) {
  if (t.kind === "safety") {
    return (
      <div className="turn safety" role="alert">
        <div className="who">Check-in paused</div>
        <p style={{ whiteSpace: "pre-line", fontSize: "1.0625rem" }}>{t.text}</p>
        <p style={{ marginTop: 12, display: "flex", gap: 8, flexWrap: "wrap" }}>
          <a className="btn danger" href="tel:14416"><IconPhone />Call Tele-MANAS 14416</a>
          <a className="btn secondary" href="tel:112">Emergency 112</a>
        </p>
      </div>
    );
  }
  if (t.role === "student") {
    return <div className="turn student"><div className="who">You{t.source === "voice" ? " · spoken" : ""}</div><p>{t.text}</p></div>;
  }
  return <div className="turn interviewer"><div className="who">Check-in{t.area ? ` · ${t.area}` : ""}</div><p>{t.text}</p></div>;
}

function Recorder({ checkinId, disabled, onText }: { checkinId: string; disabled: boolean; onText: (t: string) => void }) {
  const [state, setState] = useState<"idle" | "recording" | "transcribing">("idle");
  const [seconds, setSeconds] = useState(0);
  const [msg, setMsg] = useState<string | null>(null);
  const rec = useRef<MediaRecorder | null>(null);
  const tick = useRef<number | undefined>(undefined);
  const supported = typeof window !== "undefined" && !!navigator.mediaDevices?.getUserMedia && typeof MediaRecorder !== "undefined";

  useEffect(() => () => { window.clearInterval(tick.current); rec.current?.stream.getTracks().forEach((t) => t.stop()); }, []);

  const start = async () => {
    setMsg(null);
    let stream: MediaStream;
    try {
      stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    } catch {
      setMsg("The microphone isn't available. Check the browser's permission, or type your answer.");
      return;
    }
    const chunks: Blob[] = [];
    const mr = new MediaRecorder(stream);
    mr.ondataavailable = (e) => e.data.size && chunks.push(e.data);
    mr.onstop = () => {
      stream.getTracks().forEach((t) => t.stop());
      window.clearInterval(tick.current);
      setState("transcribing");
      api.transcribe(checkinId, new Blob(chunks, { type: mr.mimeType || "audio/webm" }))
        .then((r) => {
          if (!r.text.trim()) { setMsg("We couldn't hear any words. Try again a little closer to the microphone."); return; }
          onText(r.text);
          setMsg(`Turned into text in ${r.seconds.toFixed(1)} s. Check the words, edit anything that's wrong, then send.`);
        }, (e: Error) => setMsg(e.message))
        .finally(() => setState("idle"));
    };
    rec.current = mr;
    mr.start();
    setSeconds(0);
    setState("recording");
    tick.current = window.setInterval(() => setSeconds((s) => {
      if (s + 1 >= MAX_SECONDS) mr.state === "recording" && mr.stop();
      return s + 1;
    }), 1000);
  };

  if (!supported) return <p className="note">Voice answers need a browser with microphone support. Typing works everywhere.</p>;
  return (
    <div style={{ display: "flex", gap: 12, alignItems: "center", flexWrap: "wrap" }}>
      {state === "recording" ? (
        <>
          <button className="btn danger" onClick={() => rec.current?.stop()}><IconStop />Stop recording</button>
          <span className="rec" role="status"><i aria-hidden="true" />Recording {seconds}s of {MAX_SECONDS}s</span>
        </>
      ) : (
        <button className="btn secondary" onClick={start} disabled={disabled || state === "transcribing"}>
          <IconMic />{state === "transcribing" ? "Turning speech into text…" : "Answer by voice"}
        </button>
      )}
      {msg && <span className="note" role="status" style={{ flex: "1 1 260px" }}>{msg}</span>}
    </div>
  );
}

export function SummaryPage({ checkinId }: { checkinId: string }) {
  const s = useAsync(() => api.summary(checkinId), [checkinId]);
  const [confirming, setConfirming] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  if (s.error) return <div className="page-narrow"><ErrorNote message={s.error} retry={s.reload} /></div>;
  if (!s.data) return <div className="page-narrow"><Loading what="your summary" /></div>;
  const d = s.data;
  const share = () => {
    if (!d.invite_id) return;
    setBusy(true);
    api.share(d.invite_id).then(() => { setConfirming(false); s.reload(); }, (e: Error) => setError(e.message)).finally(() => setBusy(false));
  };

  return (
    <div className="page-narrow">
      <h1>Your check-in summary</h1>
      {d.urgent ? (
        <div className="turn safety" style={{ marginTop: 20 }} role="alert">
          <p style={{ whiteSpace: "pre-line", fontSize: "1.0625rem" }}>{d.student.summary}</p>
          <p style={{ marginTop: 12, display: "flex", gap: 8, flexWrap: "wrap" }}>
            <a className="btn danger" href="tel:14416"><IconPhone />Call Tele-MANAS 14416</a>
            <a className="btn secondary" href="tel:112">Emergency 112</a>
          </p>
        </div>
      ) : (
        <p className="measure" style={{ marginTop: 14, fontSize: "1.0625rem" }}>{d.student.summary}</p>
      )}

      {d.student.heard.length > 0 && (
        <section className="section" aria-labelledby="heard">
          <h2 id="heard">What we heard</h2>
          <ul className="list-plain" style={{ marginTop: 10 }}>
            {d.student.heard.map((h) => (
              <li key={h.turn}><span className="label" style={{ display: "block" }}>{h.title}</span><span className="quote">{h.quote}</span></li>
            ))}
          </ul>
        </section>
      )}
      {d.student.next_steps.length > 0 && (
        <section className="section" aria-labelledby="steps">
          <h2 id="steps">Small steps you could try</h2>
          <ol className="list-bullets" style={{ marginTop: 10 }}>{d.student.next_steps.map((x) => <li key={x}>{x}</li>)}</ol>
        </section>
      )}
      <p className="note measure" style={{ marginTop: 20 }}>{d.student.support}</p>

      <section className="section" aria-labelledby="sharing">
        <h2 id="sharing">Share with your mentor?</h2>
        {d.shared ? (
          <p style={{ marginTop: 10, display: "flex", gap: 8, alignItems: "center" }}><IconCheck />Shared. Your mentor can now read this check-in.</p>
        ) : (
          <>
            <p className="measure" style={{ marginTop: 10 }}>
              If you share, your mentor sees a short note for each topic next to your own words, and the full conversation.
              {d.urgent ? " Your mentor has already been asked to contact you because the check-in was paused." : " If you don't, they only see that you finished."}
            </p>
            {!confirming ? (
              <div style={{ display: "flex", gap: 10, marginTop: 16, flexWrap: "wrap" }}>
                <button className="btn" onClick={() => setConfirming(true)}>Share with my mentor</button>
                <Link to="/student" className="btn quiet">Keep it private for now</Link>
              </div>
            ) : (
              <div className="notice" style={{ marginTop: 16 }}>
                <p>Share this check-in with your mentor? This can't be undone in the demo.</p>
                <div style={{ display: "flex", gap: 10, marginTop: 12 }}>
                  <button className="btn" onClick={share} disabled={busy}>{busy ? "Sharing…" : "Yes, share it"}</button>
                  <button className="btn quiet" onClick={() => setConfirming(false)}>Cancel</button>
                </div>
                {error && <p className="error" style={{ marginTop: 8 }}>{error}</p>}
              </div>
            )}
          </>
        )}
      </section>
    </div>
  );
}
