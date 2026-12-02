import { useState } from "react";
import { api, CHECKPOINT_LABEL, pct, shortId, type DomainEntry, type MentorReport } from "../api";
import { Link } from "../router";
import { Concern, ErrorNote, fmtDate, IconBack, IconLock, Loading, StatusPill, TierMark, useAsync, TableScroll, useNarrow } from "../components/ui";

const ORDER = { urgent: 0, shared: 1, completed: 2, in_progress: 3, invited: 4 };

export function ReportsPage() {
  const inv = useAsync(() => api.invites(), []);
  const rows = (inv.data ?? []).slice().sort((a, b) => ORDER[a.status] - ORDER[b.status]);
  const narrow = useNarrow();
  return (
    <div className="page">
      <div className="headrow">
        <h1>Check-in reports</h1>
        <span className="muted">Every invite you have sent. You can read a report once the student shares it.</span>
      </div>
      {inv.error && <ErrorNote message={inv.error} retry={inv.reload} />}
      {inv.loading && !inv.data && <Loading what="invites" />}
      {inv.data && rows.length === 0 && (
        <div className="empty measure">
          <p>No invites yet. Open a student from the <Link to="/mentor">students chart</Link> and invite them to a check-in.</p>
        </div>
      )}
      {rows.length > 0 && (
        <TableScroll label="Check-in invites"><table className="chart">
          <thead><tr>
            <th scope="col">Student</th><th scope="col" className="hide-sm">Module</th><th scope="col" className="hide-sm">Checkpoint</th><th scope="col">Check-in</th>
            <th scope="col" className="hide-sm">Invited</th><th scope="col" className="hide-sm">Follow-ups</th>
            <th scope="col" className="actions hide-sm"><span className="sr-only">Action</span></th>
          </tr></thead>
          <tbody>
            {rows.map((r) => {
              const [module, pres] = r.student_key.split("-");
              const readable = r.status === "shared" || r.status === "urgent";
              return (
                <tr key={r.id} className={r.status === "urgent" && r.followups === 0 ? "urgent" : undefined}>
                  <td><Link className="rowlink" to={`/mentor/students/${encodeURIComponent(r.student_key)}?cp=${r.checkpoint}`}>{shortId(r.student_key)}</Link></td>
                  <td className="hide-sm">{module} {pres}</td>
                  <td className="hide-sm">{CHECKPOINT_LABEL[r.checkpoint]}</td>
                  <td>{readable && narrow ? <Link to={`/mentor/reports/${r.id}`} className="pilllink"><StatusPill status={r.status} /></Link>
                    : <StatusPill status={r.status} />}</td>
                  <td className="hide-sm">{fmtDate(r.created_at)}</td>
                  <td className="hide-sm">{r.followups || "None"}</td>
                  <td className="actions hide-sm">
                    {readable
                      ? <Link to={`/mentor/reports/${r.id}`} className="btn secondary small">{r.status === "urgent" ? "Open note" : "Open report"}</Link>
                      : <span className="note">{r.status === "completed" ? "Not shared" : "Waiting"}</span>}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table></TableScroll>
      )}
    </div>
  );
}

export function ReportPage({ inviteId }: { inviteId: string }) {
  const r = useAsync(() => api.mentorReport(inviteId), [inviteId]);
  return (
    <div className="page">
      <Link to="/mentor/reports" className="backlink"><IconBack />All check-in reports</Link>
      {r.error && <ErrorNote message={r.error} retry={r.reload} />}
      {r.loading && !r.data && <Loading what="the report" />}
      {r.data && <ReportView data={r.data} reload={r.reload} />}
    </div>
  );
}

function ReportView({ data, reload }: { data: MentorReport; reload: () => void }) {
  const { invite, report } = data;
  const header = report?.header;
  return (
    <>
      <div className="headrow" style={{ marginBottom: 4 }}>
        <h1>Check-in with student <span className="mono">{shortId(invite.student_key)}</span></h1>
        <StatusPill status={invite.status} />
      </div>
      <p className="muted" style={{ marginBottom: 20 }}>
        {invite.student_key.split("-").slice(0, 2).join(" ")} · {CHECKPOINT_LABEL[invite.checkpoint]} · invited {fmtDate(invite.created_at)}
        {invite.shared_at ? ` · shared ${fmtDate(invite.shared_at)}` : ""}
      </p>

      {report?.urgent && report.urgent_followup && (
        <div className="plate" role="alert" style={{ marginBottom: 24 }}>
          <h2 style={{ marginBottom: 8 }}>Contact this student today</h2>
          <p className="measure">The check-in was paused because the student wrote:</p>
          <p className="display" style={{ fontSize: "1.5rem", margin: "10px 0 12px", maxWidth: "40ch" }}>“{report.urgent_followup.student_words}”</p>
          <p className="measure">{typeof report.urgent_followup.action === "string" ? report.urgent_followup.action : report.urgent_followup.action.join(" ")}</p>
          {data.visible === "urgent_only" && (
            <p className="measure" style={{ marginTop: 12, display: "flex", gap: 8 }}>
              <IconLock />The rest of the conversation stays private unless the student shares it. Safety is the one thing shared without asking.
            </p>
          )}
        </div>
      )}

      {data.visible === "none" && (
        <div className="notice measure" style={{ display: "flex", gap: 10 }}>
          <IconLock />
          <div><p><strong>Not shared.</strong> {data.reason}</p>
            <p className="note" style={{ marginTop: 4 }}>The student reads their summary first and decides whether you see this.</p></div>
        </div>
      )}

      {data.visible === "full" && report?.mentor && (
        <div className="cols">
          <aside className="panel" style={{ alignSelf: "start" }} aria-label="Context">
            <h2 className="h3" style={{ marginBottom: 8 }}>Context</h2>
            <dl className="kv">
              {header?.tier && <><dt>Support</dt><dd><TierMark tier={header.tier} /></dd></>}
              {header?.probability !== undefined && <><dt>Estimate</dt><dd>{pct(header.probability)}</dd></>}
              <dt>Questions</dt><dd>{header?.questions_asked ?? "n/a"}</dd>
              <dt>Voice answers</dt><dd>{header?.voice_answers ?? 0}</dd>
              <dt>Interviewer</dt><dd>{String(header?.interviewer ?? "n/a")}</dd>
            </dl>
            {header?.top_drivers && header.top_drivers.length > 0 && (
              <><h2 className="h3" style={{ margin: "16px 0 6px" }}>Flagged because</h2>
                <ul className="list-bullets note">{header.top_drivers.map((d) => <li key={d}>{d}</li>)}</ul></>
            )}
            {report.grounding && (
              <p className="note" style={{ marginTop: 16 }}>
                {report.grounding.evidence_total} quotes checked word for word against the transcript
                {report.grounding.evidence_dropped ? `; ${report.grounding.evidence_dropped} that didn't match were removed` : ""}.
              </p>
            )}
          </aside>
          <div>
            <p className="measure" style={{ fontSize: "1.0625rem" }}>{report.mentor.summary}</p>
            <AreasTable domains={report.mentor.domains} focus={report.mentor.focus_domains} />
            {Array.isArray(header?.notes) && (
              <ul className="list-bullets note" style={{ marginTop: 14 }}>{(header.notes as string[]).map((n) => <li key={n}>{n}</li>)}</ul>
            )}
            <section className="section" aria-labelledby="transcript">
              <h2 id="transcript">Full conversation</h2>
              <div className="transcript">
                {data.transcript?.map((t) => (
                  <div key={t.index} id={`turn-${t.index}`}>
                    <span className="note">Turn {t.index}</span>
                    <span className="label">{t.role === "student" ? `Student${t.source === "voice" ? " · voice" : ""}` : "Check-in"}</span>
                    <span style={{ whiteSpace: "pre-line" }}>{t.text}</span>
                  </div>
                ))}
              </div>
            </section>
          </div>
        </div>
      )}

      {data.visible !== "none" && <Followups data={data} reload={reload} />}
    </>
  );
}

function AreasTable({ domains, focus }: { domains: DomainEntry[]; focus: string[] }) {
  return (
    <table className="chart stack" style={{ marginTop: 18 }}>
      <thead><tr>
        <th scope="col">Area</th><th scope="col">Makes study harder?</th><th scope="col">What the student said</th>
        <th scope="col">Suggested step</th>
      </tr></thead>
      <tbody>
        {domains.map((d) => (
          <tr key={d.domain}>
            <td style={{ verticalAlign: "top" }}><strong>{d.title}</strong>
              {focus.includes(d.domain) && <div className="note focus"><span className="focusmark" aria-hidden="true" />Focus area</div>}</td>
            <td style={{ verticalAlign: "top" }} data-label="Makes study harder?">{d.status === "discussed" || d.status === "brief" ? <Concern level={d.concern} /> :
              <span className="note">{d.status === "declined" ? "Preferred not to say" : "Not reached"}</span>}</td>
            <td style={{ verticalAlign: "top" }}>
              {/* Only the student's own words: the 1.5B model's paraphrase can overstate them
                  (it turned "I just stopped opening the website" into "website access issues"). */}
              {d.evidence.map((e, i) => (
                <p key={e.turn + e.quote} style={{ marginTop: i ? 6 : 0 }}>
                  <span className="quote">{e.quote}</span><a className="turnref" href={`#turn-${e.turn}`}>turn {e.turn}</a>
                </p>
              ))}
              {d.evidence.length === 0 && d.observation && <p>{d.observation}</p>}
            </td>
            <td style={{ verticalAlign: "top" }} data-label="Suggested step">{d.suggested_step}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

const ACTIONS = [["contacted", "Contacted the student"], ["meeting_booked", "Meeting booked"], ["referred", "Referred to student services"],
  ["no_action_needed", "No action needed"], ["note", "Note only"]] as const;

function Followups({ data, reload }: { data: MentorReport; reload: () => void }) {
  const [action, setAction] = useState<string>(data.invite.urgent ? "contacted" : "meeting_booked");
  const [note, setNote] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const save = () => {
    setBusy(true);
    api.followup(data.invite.id, action, note).then(() => { setNote(""); reload(); }, (e: Error) => setError(e.message)).finally(() => setBusy(false));
  };
  return (
    <section className="section" aria-labelledby="fu">
      <h2 id="fu">Follow-up</h2>
      {data.followups.length > 0 && (
        <ul className="list-plain" style={{ margin: "8px 0 16px" }}>
          {data.followups.map((f) => (
            <li key={f.id}><strong>{ACTIONS.find(([k]) => k === f.action)?.[1] ?? f.action}</strong>
              <span className="note"> · {fmtDate(f.created_at)}</span>{f.note && <span> · {f.note}</span>}</li>
          ))}
        </ul>
      )}
      <div style={{ display: "flex", gap: 12, flexWrap: "wrap", alignItems: "flex-end", maxWidth: 760 }}>
        <div className="field"><label className="label" htmlFor="fa">What happened</label>
          <select id="fa" value={action} onChange={(e) => setAction(e.target.value)}>{ACTIONS.map(([k, l]) => <option key={k} value={k}>{l}</option>)}</select></div>
        <div className="field" style={{ flex: 1, minWidth: 220 }}><label className="label" htmlFor="fn">Note (optional)</label>
          <input id="fn" type="text" value={note} onChange={(e) => setNote(e.target.value)} placeholder="e.g. Meeting on Friday at 3pm" /></div>
        <button className="btn" onClick={save} disabled={busy}>{busy ? "Saving…" : "Record follow-up"}</button>
      </div>
      {error && <p className="error" style={{ marginTop: 8 }}>{error}</p>}
    </section>
  );
}
