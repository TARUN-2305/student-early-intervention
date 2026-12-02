import { useEffect, useRef, useState } from "react";
import { api, CHECKPOINT_LABEL, pct, type Student, type WhatIf } from "../api";
import { Link } from "../router";
import { ErrorNote, IconBack, Loading, StatusPill, TierMark, useAsync } from "../components/ui";

export function StudentPage({ studentKey, checkpoint }: { studentKey: string; checkpoint: string }) {
  const s = useAsync(() => api.student(studentKey, checkpoint), [studentKey, checkpoint]);
  const back = `/mentor?cp=${checkpoint}`;
  return (
    <div className="page">
      <Link to={back} className="backlink"><IconBack />All students at {CHECKPOINT_LABEL[checkpoint]?.toLowerCase()}</Link>
      {s.error && <ErrorNote message={s.error} retry={s.reload} />}
      {s.loading && !s.data && <Loading what="this student" />}
      {s.data && <StudentView st={s.data} reload={s.reload} />}
    </div>
  );
}

function StudentView({ st, reload }: { st: Student; reload: () => void }) {
  return (
    <>
      <div className="headrow" style={{ marginBottom: 4 }}>
        <h1>Student <span className="mono">{st.id_student}</span></h1>
        <TierMark tier={st.tier} />
      </div>
      <p className="muted">
        Module {st.module}, {st.presentation} presentation · day {st.cutoff_day} of {st.course_length_days}
        {" "}({pct(st.cutoff_day / st.course_length_days)} of the course)
      </p>
      <CourseLine day={st.cutoff_day} length={st.course_length_days} />

      <div className="cols" style={{ marginTop: 28 }}>
        <aside aria-label="Check-in"><CheckinPanel st={st} reload={reload} /></aside>
        <div>
          <Estimate st={st} />
          <section className="section" aria-labelledby="why">
            <h2 id="why">Why the model estimates this</h2>
            <p className="note measure" style={{ marginBottom: 16 }}>
              What moved this student's estimate up or down compared with a typical student. These describe the
              model's reasoning, not the causes of the student's situation.
            </p>
            <Drivers st={st} />
          </section>
          <WhatIfPanel st={st} />
        </div>
      </div>
    </>
  );
}

function CourseLine({ day, length }: { day: number; length: number }) {
  const at = (d: number) => `${(d / length) * 100}%`;
  return (
    <div className="miniroute" aria-hidden="true">
      <div className="line" />
      {[28, 56, 84].map((d) => <span key={d} className={`stop${d === day ? " here" : ""}`} style={{ left: at(d) }} />)}
      <span className="cap" style={{ left: at(day) }}>day {day}</span>
      <span className="cap" style={{ left: "calc(100% - 40px)" }}>day {length}</span>
    </div>
  );
}

function Estimate({ st }: { st: Student }) {
  const at = (p: number) => `${p * 100}%`;
  const n = Math.round(st.probability * 100);
  return (
    <section aria-labelledby="est">
      <h2 id="est">Estimated chance of not completing the course: {pct(st.probability)}</h2>
      <p className="measure" style={{ marginTop: 6 }}>
        In the 2013 courses the model learned from, about {n} of every 100 students given an estimate like this one
        failed or withdrew. It is a reason to talk to the student, not a verdict.
      </p>
      <div className="scale" role="img" aria-label={`Estimate ${pct(st.probability)}. Check-in suggested from ${pct(st.threshold)}, priority from 70%.`}>
        <div className="bar" />
        <div className="seg" style={{ left: at(st.threshold), width: `calc(${at(0.7)} - ${at(st.threshold)})`, background: "var(--blue)" }} />
        <div className="seg" style={{ left: at(0.7), right: 0, background: "var(--red)" }} />
        <span className="tick" style={{ left: at(st.threshold) }} /><span className="tcap" style={{ left: at(st.threshold) }}>check-in suggested from {pct(st.threshold)}</span>
        <span className="tick" style={{ left: at(0.7) }} /><span className="tcap" style={{ left: at(0.7) }}>priority from 70%</span>
        <span className="you" style={{ left: at(st.probability) }}>{pct(st.probability)}</span>
      </div>
    </section>
  );
}

function Drivers({ st, list }: { st: Student; list?: Student["drivers"] }) {
  const drivers = (list ?? st.drivers).slice().sort((a, b) => Math.abs(b.contribution) - Math.abs(a.contribution)).slice(0, 7);
  const max = Math.max(...drivers.map((d) => Math.abs(d.contribution)), 1e-6);
  return (
    <div className="drivers">
      {drivers.map((d) => (
        <div key={d.feature} style={{ display: "contents" }}>
          <span>{d.label}</span>
          <span className="track" aria-hidden="true">
            <span className={`fill ${d.direction}`} style={{ width: `${(Math.abs(d.contribution) / max) * 50}%` }} />
          </span>
          <span className="note">{d.direction === "raises" ? "raises" : "lowers"} · value {fmt(d.value)}</span>
        </div>
      ))}
    </div>
  );
}

const fmt = (v: number | null) => (v === null || v === undefined ? "n/a" : Number.isInteger(v) ? String(v) : v.toFixed(2));

function WhatIfPanel({ st }: { st: Student }) {
  const initial = Object.fromEntries(Object.entries(st.levers).map(([k, l]) => [k, l.value]));
  const [values, setValues] = useState<Record<string, number>>(initial);
  const [result, setResult] = useState<WhatIf | null>(null);
  const [error, setError] = useState<string | null>(null);
  const timer = useRef<number | undefined>(undefined);
  const edits = Object.fromEntries(Object.entries(values).filter(([k, v]) => v !== initial[k]));

  useEffect(() => {
    window.clearTimeout(timer.current);
    if (Object.keys(edits).length === 0) { setResult(null); return; }
    timer.current = window.setTimeout(() => {
      api.whatif(st.key, st.checkpoint, edits).then((r) => { setResult(r); setError(null); }, (e: Error) => setError(e.message));
    }, 250);
    return () => window.clearTimeout(timer.current);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [JSON.stringify(edits)]);

  return (
    <section className="section" aria-labelledby="whatif">
      <div className="headrow" style={{ marginBottom: 6 }}>
        <h2 id="whatif">What if things changed?</h2>
        {Object.keys(edits).length > 0 && <button className="btn quiet small" onClick={() => setValues(initial)}>Reset</button>}
      </div>
      <p className="note measure" style={{ marginBottom: 16 }}>
        Move only things a student can change. This is a model scenario: how the estimate responds, not a promise of
        what would happen.
      </p>
      <div className="levers">
        {Object.entries(st.levers).map(([k, l]) => (
          <div className="lever" key={k}>
            <label htmlFor={`lv-${k}`}>{l.label}{l.note ? <span className="note"> · {l.note}</span> : null}</label>
            <input id={`lv-${k}`} type="range" min={l.min} max={l.max} step={l.step} value={values[k]}
              onChange={(e) => setValues({ ...values, [k]: Number(e.target.value) })} />
            <output htmlFor={`lv-${k}`}>{fmt(values[k])}{values[k] !== initial[k] ? " *" : ""}</output>
          </div>
        ))}
      </div>
      <div aria-live="polite" style={{ marginTop: 18 }}>
        {error && <p className="error">{error}</p>}
        {result && (
          <div className="notice yellow">
            <p><strong>Scenario estimate: {pct(result.after.probability)}</strong> (now {pct(result.before.probability)},
              {" "}{result.delta <= 0 ? "down" : "up"} {Math.abs(Math.round(result.delta * 100))} points) · <TierMark tier={result.after.tier} /></p>
            <p className="note" style={{ marginTop: 4 }}>{result.note}</p>
          </div>
        )}
      </div>
    </section>
  );
}

function CheckinPanel({ st, reload }: { st: Student; reload: () => void }) {
  const latest = st.invites[0];
  const open = latest && (latest.status === "invited" || latest.status === "in_progress");
  const [confirming, setConfirming] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const send = () => {
    setBusy(true);
    api.invite(st.key, st.checkpoint).then(() => { setConfirming(false); reload(); }, (e: Error) => setError(e.message)).finally(() => setBusy(false));
  };

  return (
    <div className="panel">
      <h2 style={{ marginBottom: 10 }}>Check-in</h2>
      <p style={{ marginBottom: 12 }}><StatusPill status={latest?.status ?? null} /></p>
      {latest && (latest.status === "shared" || latest.status === "urgent") && (
        <Link to={`/mentor/reports/${latest.id}`} className="btn" style={{ width: "100%" }}>Open report</Link>
      )}
      {latest?.status === "completed" && <p className="note">The student finished the check-in and hasn't shared it. That is their choice.</p>}
      {open && (
        <div className="list-plain">
          <p className="note">Waiting for the student. In the demo, open their link to play the student's part.</p>
          <Link to={`/invite/${latest.id}`} className="btn secondary">Open the student's link</Link>
        </div>
      )}
      {!open && !confirming && (
        <button className="btn" style={{ width: "100%", marginTop: latest ? 16 : 0 }} onClick={() => setConfirming(true)}>
          {latest ? "Invite again" : "Invite to a check-in"}
        </button>
      )}
      {confirming && (
        <div className="notice" style={{ marginTop: 8 }}>
          <h3 style={{ marginBottom: 6 }}>The student will see</h3>
          <ul className="list-bullets" style={{ fontSize: "0.9375rem" }}>{st.facts.map((f) => <li key={f}>{sentence(f)}</li>)}</ul>
          <p className="note" style={{ marginTop: 10 }}>They won't see the estimate, the tier or the model's reasons.</p>
          <div style={{ display: "flex", gap: 8, marginTop: 16 }}>
            <button className="btn" onClick={send} disabled={busy}>{busy ? "Sending…" : "Send invite"}</button>
            <button className="btn quiet" onClick={() => setConfirming(false)}>Cancel</button>
          </div>
          {error && <p className="error" style={{ marginTop: 8 }}>{error}</p>}
        </div>
      )}
      <hr style={{ border: 0, borderTop: "1px solid var(--rule)", margin: "20px 0 14px" }} />
      <h3 style={{ marginBottom: 6 }}>Facts the check-in opens with</h3>
      <ul className="list-bullets note">{st.facts.map((f) => <li key={f}>{sentence(f)}</li>)}</ul>
    </div>
  );
}

const sentence = (s: string) => s.charAt(0).toUpperCase() + s.slice(1);
