import { useEffect, useState } from "react";
import { api, CHECKPOINT_LABEL, shortId } from "../api";
import { Link, navigate } from "../router";
import { ErrorNote, fmtDate, Loading, StatusPill, useAsync, TableScroll } from "../components/ui";

export function StudentHome() {
  const inv = useAsync(() => api.demoInvites(), []);
  return (
    <div className="page-narrow">
      <h1>Your check-in invitations</h1>
      <p className="measure muted" style={{ marginTop: 10 }}>
        In real use, a student opens the link their mentor sends. In this demo, pick an invite below to play the
        student's part.
      </p>
      <div style={{ marginTop: 24 }}>
        {inv.error && <ErrorNote message={inv.error} retry={inv.reload} />}
        {inv.loading && !inv.data && <Loading what="invitations" />}
        {inv.data && inv.data.length === 0 && (
          <p className="empty">No invitations yet. Switch to <Link to="/mentor">Mentor</Link>, open a student and invite them.</p>
        )}
        {inv.data && inv.data.length > 0 && (
          <TableScroll label="Your check-ins"><table className="chart">
            <thead><tr><th scope="col">Student</th><th scope="col" className="hide-sm">Checkpoint</th><th scope="col">Status</th><th scope="col" className="hide-sm">Sent</th>
              <th scope="col" className="actions hide-sm"><span className="sr-only">Open</span></th></tr></thead>
            <tbody>{inv.data.map((i) => (
              <tr key={i.id}>
                <td><Link to={`/invite/${i.id}`} className="rowlink">{shortId(i.student_key)}</Link></td><td className="hide-sm">{CHECKPOINT_LABEL[i.checkpoint]}</td>
                <td><StatusPill status={i.status} audience="student" /></td><td className="hide-sm">{fmtDate(i.created_at)}</td>
                <td className="actions hide-sm"><Link to={`/invite/${i.id}`} className="btn secondary small">Open</Link></td>
              </tr>))}
            </tbody>
          </table></TableScroll>
        )}
      </div>
    </div>
  );
}

export function InvitePage({ inviteId }: { inviteId: string }) {
  const inv = useAsync(() => api.studentInvite(inviteId), [inviteId]);
  const [agreed, setAgreed] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const d = inv.data;
    if (!d?.checkin_id) return;
    navigate(d.status === "in_progress" ? `/checkin/${d.checkin_id}` : `/checkin/${d.checkin_id}/summary`, { replace: true });
  }, [inv.data]);

  const start = () => {
    setBusy(true);
    api.start(inviteId).then((v) => navigate(`/checkin/${v.id}`), (e: Error) => { setError(e.message); setBusy(false); });
  };

  if (inv.error) return <div className="page-narrow"><ErrorNote message={inv.error} retry={inv.reload} /></div>;
  if (!inv.data || inv.data.checkin_id) return <div className="page-narrow"><Loading what="your invitation" /></div>;
  const d = inv.data;
  return (
    <div className="page-narrow">
      <h1>Your mentor would like to check in</h1>
      <p className="muted" style={{ marginTop: 8 }}>
        Module {d.module} · day {d.cutoff_day} of {d.course_length_days} ({Math.round(d.share_of_course * 100)}% of the way through)
      </p>

      <section style={{ marginTop: 28 }} aria-labelledby="noticed">
        <h2 id="noticed">What showed up in your course activity</h2>
        <ul className="list-bullets" style={{ marginTop: 10 }}>{d.facts.map((f) => <li key={f}>{f[0].toUpperCase() + f.slice(1)}</li>)}</ul>
        <p className="note" style={{ marginTop: 8 }}>These are facts from the course website, not judgements. They are why your mentor asked.</p>
      </section>

      <section className="section" aria-labelledby="how">
        <h2 id="how">How the check-in works</h2>
        <ul className="list-bullets measure" style={{ marginTop: 10 }}>
          <li>A few short questions about your study routine, workload, the material and how things are going. About 5 to 10 minutes.</li>
          <li>Type your answers, or speak them. Speech is turned into text on this computer, you check the words, and the recording is not kept.</li>
          <li>You can skip any question. Just say you'd rather not answer.</li>
          <li>This is not a test and not a diagnosis. Nothing you say changes any score or mark.</li>
          <li>At the end you read your summary first, then decide whether to share it with your mentor.</li>
          <li>One exception: if you tell us you might be in danger, the check-in pauses and your mentor is told to contact you, so a person can help.</li>
        </ul>
      </section>

      <div className="notice" style={{ marginTop: 28 }}>
        <label className="check">
          <input type="checkbox" checked={agreed} onChange={(e) => setAgreed(e.target.checked)} />
          <span>I understand how this works and I'd like to start the check-in.</span>
        </label>
        <div style={{ display: "flex", gap: 10, marginTop: 16, flexWrap: "wrap" }}>
          <button className="btn" disabled={!agreed || busy} onClick={start}>{busy ? "Starting…" : "Start the check-in"}</button>
          <Link to="/student" className="btn quiet">Not now</Link>
        </div>
        {error && <p className="error" style={{ marginTop: 10 }}>{error}</p>}
      </div>
    </div>
  );
}
