import { useEffect, type ReactElement } from "react";
import { match, navigate, useLocation } from "./router";
import { Shell } from "./components/ui";
import { CohortPage } from "./pages/Cohort";
import { StudentPage } from "./pages/Student";
import { ReportsPage, ReportPage } from "./pages/Reports";
import { StudentHome, InvitePage } from "./pages/Invite";
import { CheckinPage, SummaryPage } from "./pages/Checkin";
import { AboutPage } from "./pages/About";

export function App() {
  const { path, query } = useLocation();
  useEffect(() => { if (path === "/") navigate("/mentor", { replace: true }); }, [path]);

  const studentSide = path.startsWith("/student") || path.startsWith("/invite") || path.startsWith("/checkin");
  const aboutRole = query.get("as") === "student" ? "student" : "mentor";
  const role = studentSide ? "student" : path === "/about" ? aboutRole : "mentor";

  let page: ReactElement;
  let p: Record<string, string> | null;
  if (path === "/mentor") page = <CohortPage query={query} />;
  else if ((p = match("/mentor/students/:key", path))) page = <StudentPage studentKey={p.key} checkpoint={query.get("cp") ?? "week_8"} />;
  else if (path === "/mentor/reports") page = <ReportsPage />;
  else if ((p = match("/mentor/reports/:id", path))) page = <ReportPage inviteId={p.id} />;
  else if (path === "/student") page = <StudentHome />;
  else if ((p = match("/invite/:id", path))) page = <InvitePage inviteId={p.id} />;
  else if ((p = match("/checkin/:id/summary", path))) page = <SummaryPage checkinId={p.id} />;
  else if ((p = match("/checkin/:id", path))) page = <CheckinPage checkinId={p.id} />;
  else if (path === "/about") page = <AboutPage audience={role} />;
  else page = <div className="page-narrow"><h1>Page not found</h1><p className="muted" style={{ marginTop: 12 }}>This address doesn't match a page in the app.</p></div>;

  return <Shell role={role} path={path}>{page}</Shell>;
}
