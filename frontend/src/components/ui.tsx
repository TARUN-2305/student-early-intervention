import { useCallback, useEffect, useRef, useState, type ReactNode, type SVGProps } from "react";
import { STATUS_LABEL, TIER_LABEL, type InviteStatus, type Tier } from "../api";
import { Link } from "../router";

// ------------------------------------------------------------------ icons (one stroke family, 1.75px)
const Svg = (props: SVGProps<SVGSVGElement>) => (
  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth={1.75} strokeLinecap="round"
    strokeLinejoin="round" aria-hidden="true" focusable="false" {...props} />
);
export const IconBack = () => <Svg><path d="M15 6l-6 6 6 6" /></Svg>;
export const IconMic = () => <Svg><rect x="9" y="3" width="6" height="11" rx="3" /><path d="M5 11a7 7 0 0 0 14 0M12 18v3" /></Svg>;
export const IconStop = () => <Svg><rect x="6" y="6" width="12" height="12" rx="1.5" /></Svg>;
export const IconSend = () => <Svg><path d="M4 12h14M13 6l6 6-6 6" /></Svg>;
export const IconCheck = () => <Svg><path d="M5 12.5l4.5 4.5L19 7.5" /></Svg>;
export const IconLock = () => <Svg><rect x="5" y="10.5" width="14" height="10" rx="1.5" /><path d="M8 10.5V8a4 4 0 0 1 8 0v2.5" /></Svg>;
export const IconAlert = () => (
  <Svg width={14} height={14}><circle cx="12" cy="12" r="9" /><path d="M12 7.5v5.5" /><path d="M12 16.5v.01" strokeWidth={2.5} /></Svg>
);
export const IconPhone = () => <Svg><path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a1 1 0 0 1-1 1A16 16 0 0 1 4 5a1 1 0 0 1 1-1z" /></Svg>;

// ------------------------------------------------------------------ marks: state is a shape, then a word
export function TierMark({ tier, compact = false }: { tier: Tier; compact?: boolean }) {
  // compact: the shape alone, with the words kept for screen readers (phone chart rows)
  return <span className="tier"><i className={`mark ${tier}`} aria-hidden="true" />
    {compact ? <span className="sr-only">{TIER_LABEL[tier]}</span> : TIER_LABEL[tier]}</span>;
}

/** True on phone-width screens, where tables drop columns and a few cells change their span. */
export function useNarrow(query = "(max-width: 900px)") {
  const [narrow, setNarrow] = useState(() => typeof window !== "undefined" && window.matchMedia(query).matches);
  useEffect(() => {
    const mq = window.matchMedia(query);
    const on = () => setNarrow(mq.matches);
    mq.addEventListener("change", on);
    return () => mq.removeEventListener("change", on);
  }, [query]);
  return narrow;
}

// The student's own list uses their words: a student never sees the mentor's "Contact today".
const STUDENT_STATUS_LABEL: Record<InviteStatus, string> = {
  invited: "Waiting for you", in_progress: "Started", completed: "Finished, kept private",
  shared: "Shared with your mentor", urgent: "Paused, your mentor will be in touch",
};

export function StatusPill({ status, audience = "mentor" }: { status: InviteStatus | null; audience?: "mentor" | "student" }) {
  if (!status) return <span className="pill none">Not invited</span>;
  if (audience === "student") return <span className={`pill student ${status}`}>{STUDENT_STATUS_LABEL[status]}</span>;
  return <span className={`pill ${status}`}>{status === "urgent" && <IconAlert />}{STATUS_LABEL[status]}</span>;
}

const CONCERN_TEXT = { none: "Not raised", some: "Some difficulty", clear: "Clear difficulty", unknown: "Not discussed" };
export function Concern({ level }: { level: "none" | "some" | "clear" | "unknown" }) {
  return <span className={`concern ${level}`}><i aria-hidden="true" />{CONCERN_TEXT[level]}</span>;
}

// ------------------------------------------------------------------ shell
export function Shell({ role, path, children }: { role: "mentor" | "student"; path: string; children: ReactNode }) {
  const nav = role === "mentor"
    ? [["/mentor", "Students"], ["/mentor/reports", "Check-in reports"], ["/about", "About the model"]]
    : [["/student", "My check-ins"], ["/about", "About this tool"]];
  const current = (to: string) => (to === "/mentor" ? path === "/mentor" || path.startsWith("/mentor/students") : path.startsWith(to));
  return (
    <>
      <a href="#main" className="sr-only">Skip to content</a>
      <header className="topbar">
        <Link to={role === "mentor" ? "/mentor" : "/student"} className="brand">Early-Warning &amp; Check-in</Link>
        <nav className="topnav" aria-label="Main">
          {nav.map(([to, label]) => <Link key={to} to={to} aria-current={current(to) ? "page" : undefined}>{label}</Link>)}
        </nav>
        <span className="demo-note">Demo on public OULAD data</span>
        <div className="roleswitch" role="group" aria-label="View as">
          <Link to="/mentor" aria-current={role === "mentor"}>Mentor</Link>
          <Link to="/student" aria-current={role === "student"}>Student</Link>
        </div>
      </header>
      <div id="main">{children}</div>
    </>
  );
}

// ------------------------------------------------------------------ the route strip: course line, checkpoints as stations
export function RouteStrip({ value, onChange, courseDays = 262 }: { value: string; onChange: (cp: string) => void; courseDays?: number }) {
  const stops = [["week_4", 28], ["week_8", 56], ["week_12", 84]] as const;
  // A broken axis: days 0-100 to scale, then a marked break to the end of the course, so the
  // boards have room without pretending day 84 is two-thirds of the way through.
  const x = (day: number) => 6 + (day / 100) * 70;
  return (
    <div className="route" role="group" aria-label="Checkpoint">
      <div className="line" aria-hidden="true" />
      <svg className="axisbreak" style={{ left: "83%" }} width="22" height="30" viewBox="0 0 22 30" aria-hidden="true">
        <rect x="4" y="0" width="12" height="30" fill="var(--ground)" />
        <path d="M2 24L10 6M12 24L20 6" stroke="var(--blue)" strokeWidth="3" />
      </svg>
      <span className="terminus" style={{ left: 40 }} aria-hidden="true">Day 0 · course starts</span>
      <span className="terminus" style={{ right: 40 }} aria-hidden="true">Day {courseDays} · final exam</span>
      {stops.map(([cp, day]) => (
        <button key={cp} className="station" style={{ left: `${x(day)}%` }} aria-pressed={value === cp} onClick={() => onChange(cp)}
          aria-label={`Day ${day}, ${Math.round((day / courseDays) * 100)}% of the course`}>
          {/* On a phone the three boards only fit as bare numbers; the page heading names the day. */}
          <span className="board"><span className="dayword">DAY </span>{day}</span>
          <small>{Math.round((day / courseDays) * 100)}% of the course{value === cp ? " · viewing" : ""}</small>
        </button>
      ))}
    </div>
  );
}

// ------------------------------------------------------------------ data loading
export function useAsync<T>(fn: () => Promise<T>, deps: unknown[]) {
  const [state, setState] = useState<{ data?: T; error?: string; loading: boolean }>({ loading: true });
  const seq = useRef(0);
  const run = useCallback(() => {
    const id = ++seq.current;
    setState((s) => ({ ...s, loading: true, error: undefined }));
    fn().then((data) => id === seq.current && setState({ data, loading: false }),
      (e: Error) => id === seq.current && setState({ error: e.message, loading: false }));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps);
  useEffect(() => { run(); }, [run]);
  return { ...state, reload: run, setData: (data: T) => setState({ data, loading: false }) };
}

/** Wide data tables scroll sideways inside their own box on narrow screens instead of widening the page.
 *  The box is focusable so keyboard users can scroll it too. */
export function TableScroll({ label, children }: { label: string; children: ReactNode }) {
  return <div className="tablewrap" role="region" aria-label={label} tabIndex={0}>{children}</div>;
}

export function Loading({ what }: { what: string }) {
  return <p className="empty" role="status">Loading {what}…</p>;
}

export function ErrorNote({ message, retry }: { message: string; retry?: () => void }) {
  return (
    <div className="notice red" role="alert">
      <p className="error">{message}</p>
      {retry && <button className="btn secondary small" style={{ marginTop: 10 }} onClick={retry}>Try again</button>}
    </div>
  );
}

/** Wrap a state change in a view transition so chart rows move to their new places instead of jumping. */
export function withTransition(update: () => void) {
  const doc = document as Document & { startViewTransition?: (cb: () => void) => unknown };
  if (doc.startViewTransition && !matchMedia("(prefers-reduced-motion: reduce)").matches) doc.startViewTransition(update);
  else update();
}

export const fmtDate = (iso: string) =>
  new Date(iso).toLocaleString("en-IN", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
