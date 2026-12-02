import { useEffect, useMemo, useState } from "react";
import { flushSync } from "react-dom";
import { api, pct, shortId, TIER_LABEL, type Cohort, type CohortItem, type Tier } from "../api";
import { Link, navigate } from "../router";
import { ErrorNote, Loading, RouteStrip, StatusPill, TierMark, useAsync, withTransition, TableScroll, useNarrow } from "../components/ui";

const TIERS: Tier[] = ["priority_checkin", "checkin_suggested", "no_flag"];
const PAGE = 50;

// Each reason stays whole; a line may break only between reasons, never inside one.
function reasons(item: CohortItem) {
  if (item.reasons.length === 0) return "No single strong reason";
  return item.reasons.map((r, i) => <span key={r}>{i > 0 && " · "}<span className="reason">{r}</span></span>);
}

// The board fills over 200 ms (styles.css .board); the chart reorders after it, never before.
const BOARD_FILL_MS = 200;

const CHECKIN_FILTERS: [string, string][] = [
  ["any", "Any"], ["none", "Not invited"], ["invited", "Invited"], ["in_progress", "In progress"],
  ["completed", "Finished, not shared"], ["shared", "Shared"], ["urgent", "Contact today"],
];

export function CohortPage({ query }: { query: URLSearchParams }) {
  const checkpoint = query.get("cp") ?? "week_8";
  const module = query.get("module") ?? "BBB";
  const presentation = query.get("pres") ?? "2014J";
  const tier = (query.get("tier") ?? "priority_checkin") as Tier | "all";
  const checkin = query.get("ci") ?? "any";
  const found = sessionStorage.getItem("lastStudent");

  const setQuery = (changes: Record<string, string>) => {
    const next = new URLSearchParams(query);
    Object.entries(changes).forEach(([k, v]) => next.set(k, v));
    navigate(`/mentor?${next}`, { replace: true });
  };

  const checkpoints = useAsync(() => api.checkpoints(), []);
  const [data, setData] = useState<Cohort | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loadingMore, setLoadingMore] = useState(false);

  const filters = { checkpoint, module, presentation, tier: tier === "all" ? undefined : tier, checkin: checkin === "any" ? undefined : checkin };
  const load = () => {
    setError(null);
    const started = performance.now();
    api.cohort({ ...filters, limit: PAGE }).then((d) => {
      const wait = Math.max(0, BOARD_FILL_MS - (performance.now() - started));
      window.setTimeout(() => withTransition(() => flushSync(() => setData(d))), wait);
    }, (e: Error) => setError(e.message));
  };
  useEffect(load, [checkpoint, module, presentation, tier, checkin]);

  const more = () => {
    if (!data) return;
    setLoadingMore(true);
    api.cohort({ ...filters, limit: PAGE, offset: data.items.length })
      .then((d) => setData({ ...data, items: [...data.items, ...d.items] }), (e: Error) => setError(e.message))
      .finally(() => setLoadingMore(false));
  };

  const cp = checkpoints.data?.find((c) => c.checkpoint === checkpoint);
  // The heading names the checkpoint whose rows are on screen, so it changes with the reorder.
  const shown = checkpoints.data?.find((c) => c.checkpoint === (data?.checkpoint ?? checkpoint));
  const modules = cp?.modules ?? [module];
  const presentations = cp?.presentations ?? [presentation];
  const total = data ? Object.values(data.tier_counts).reduce((a, b) => a + b, 0) : 0;
  const urgentKeys = useMemo(() => new Set(data?.urgent.map((u) => u.student_key)), [data]);
  // A safety stop stays pinned at the top until the mentor records a follow-up; a pinned student is not
  // repeated further down the chart.
  const pinned = useMemo(() => (data?.urgent ?? []).filter((u) => u.followups === 0), [data]);
  const pinnedKeys = useMemo(() => new Set(pinned.map((u) => u.student_key)), [pinned]);
  const narrow = useNarrow();
  const oneTier = tier !== "all";

  return (
    <>
      <RouteStrip value={checkpoint} onChange={(c) => setQuery({ cp: c })} />
      <div className="split">
        <aside className="rail" aria-label="Filters">
          <div className="field">
            <label className="label" htmlFor="module">Module</label>
            <select id="module" value={module} onChange={(e) => setQuery({ module: e.target.value })}>
              {modules.map((m) => <option key={m}>{m}</option>)}
            </select>
          </div>
          <div className="field">
            <label className="label" htmlFor="pres">Presentation</label>
            <select id="pres" value={presentation} onChange={(e) => setQuery({ pres: e.target.value })}>
              {presentations.map((p) => <option key={p} value={p}>{p} · held out</option>)}
            </select>
          </div>
          <div className="field">
            <span className="label" id="show-label">Show</span>
            <div className="filters" role="group" aria-labelledby="show-label">
              {TIERS.map((t) => (
                <button key={t} aria-pressed={tier === t} onClick={() => setQuery({ tier: t })}>
                  <TierMark tier={t} /><span className="count">{data?.tier_counts[t] ?? "·"}</span>
                </button>
              ))}
              <button aria-pressed={tier === "all"} onClick={() => setQuery({ tier: "all" })}>
                <span className="tier">Everyone</span><span className="count">{data ? total : "·"}</span>
              </button>
            </div>
          </div>
          <div className="field">
            <label className="label" htmlFor="ci">Check-in</label>
            <select id="ci" value={checkin} onChange={(e) => setQuery({ ci: e.target.value })}>
              {CHECKIN_FILTERS.map(([v, l]) => (
                <option key={v} value={v}>{l}{v !== "any" && data ? ` (${data.checkin_counts[v as keyof Cohort["checkin_counts"]] ?? 0})` : ""}</option>
              ))}
            </select>
          </div>
          <p className="note">
            Students from the 2014 courses, which the model never saw in training. The estimate uses only activity up to
            this checkpoint, and nothing from the check-in.
          </p>
        </aside>

        <section className="main" aria-labelledby="chart-title">
          <div className="headrow">
            <h1 id="chart-title">Students at day {shown?.cutoff_day ?? ""}</h1>
            <span className="muted">
              {module} {presentation} · {data ? `${total.toLocaleString("en-IN")} students` : "…"}
              {tier !== "all" && data ? ` · showing ${TIER_LABEL[tier].toLowerCase()} (${data.tier_counts[tier]})` : ""}
              {checkin !== "any" && data ? ` · check-in: ${CHECKIN_FILTERS.find(([v]) => v === checkin)?.[1].toLowerCase()} (${data.total})` : ""}
            </span>
          </div>

          {error && <ErrorNote message={error} retry={load} />}
          {!data && !error && <Loading what="students" />}
          {data && (
            <TableScroll label="Students at this checkpoint"><table className="chart cohort">
              <thead>
                <tr>
                  <th scope="col">Student</th>
                  {/* With one level filtered every row would repeat it; its width goes to the reasons instead. */}
                  {!oneTier && <th scope="col" className="hide-sm">Support</th>}
                  <th scope="col" className="num">Estimate</th>
                  <th scope="col" className="hide-sm">Main reasons</th>
                  <th scope="col">Check-in</th>
                  <th scope="col" className="actions hide-sm"><span className="sr-only">Action</span></th>
                </tr>
              </thead>
              <tbody>
                {pinned.map((u) => (
                  <tr key={`u-${u.invite_id}`} className="urgent">
                    <td><Link to={`/mentor/reports/${u.invite_id}`} className="rowlink">{shortId(u.student_key)}</Link></td>
                    <td colSpan={narrow ? 2 : oneTier ? 2 : 3}>Check-in paused for safety. A person needs to contact this student today.</td>
                    <td className="hide-sm"><StatusPill status="urgent" /></td>
                    <td className="actions hide-sm"><Link to={`/mentor/reports/${u.invite_id}`} className="btn secondary small">Open note</Link></td>
                  </tr>
                ))}
                {data.items.length === 0 && (
                  <tr><td colSpan={narrow ? 3 : oneTier ? 5 : 6} className="empty">No students in this group at this checkpoint.</td></tr>
                )}
                {data.items.filter((item) => !pinnedKeys.has(item.key)).map((item) => (
                  <Row key={item.key} item={item} checkpoint={checkpoint} found={item.key === found} urgent={urgentKeys.has(item.key)} narrow={narrow} showTier={!oneTier} />
                ))}
              </tbody>
            </table></TableScroll>
          )}
          {data && data.items.length < data.total && (
            <p style={{ marginTop: 16 }}>
              <button className="btn secondary" onClick={more} disabled={loadingMore}>
                {loadingMore ? "Loading…" : `Show the next ${PAGE}`}
              </button>
              <span className="note" style={{ marginLeft: 12 }}>Showing {data.items.length}, highest estimate first</span>
            </p>
          )}
        </section>
      </div>
    </>
  );
}

function Row({ item, checkpoint, found, urgent, narrow, showTier }:
  { item: CohortItem; checkpoint: string; found: boolean; urgent: boolean; narrow: boolean; showTier: boolean }) {
  const href = `/mentor/students/${encodeURIComponent(item.key)}?cp=${checkpoint}`;
  const status = item.checkin?.status ?? null;
  const reportReady = status === "shared" || status === "urgent";
  return (
    <tr className={found ? "found" : undefined} style={{ viewTransitionName: `r-${item.id_student}-${item.module}` }}>
      <td><span className="show-sm"><TierMark tier={item.tier} compact /> </span>
        <Link to={href} className="rowlink" onClick={() => sessionStorage.setItem("lastStudent", item.key)}>{item.id_student}</Link></td>
      {showTier && <td className="hide-sm"><TierMark tier={item.tier} /></td>}
      <td className="num">{pct(item.probability)}</td>
      <td className="reasons hide-sm">{reasons(item)}</td>
      <td>{reportReady && narrow
        ? <Link to={`/mentor/reports/${item.checkin!.invite_id}`} className="pilllink"><StatusPill status={urgent ? "urgent" : status} /></Link>
        : <StatusPill status={urgent ? "urgent" : status} />}</td>
      <td className="actions hide-sm">
        {reportReady
          ? <Link to={`/mentor/reports/${item.checkin!.invite_id}`} className="btn secondary small">Open report</Link>
          : <Link to={href} className="btn quiet small" onClick={() => sessionStorage.setItem("lastStudent", item.key)}>
              {status ? "View" : "Review"}
            </Link>}
      </td>
    </tr>
  );
}
