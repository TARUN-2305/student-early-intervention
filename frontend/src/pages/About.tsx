import { useState, type ReactNode } from "react";
import { api, CHECKPOINT_LABEL, pct, TIER_LABEL, type ModelSummary, type Tier } from "../api";
import { ErrorNote, Loading, TierMark, useAsync, TableScroll } from "../components/ui";

const MODEL_NAME: Record<string, string> = {
  random_forest: "Random forest", logistic_regression: "Logistic regression", lightgbm: "LightGBM", xgboost: "XGBoost",
};
const ATTR: Record<string, string> = {
  imd_band: "Deprivation band of home area (IMD)", gender: "Gender", age_band: "Age band", disability: "Declared disability", region: "Region",
};
// Matches GAP_LIMIT in src/models/fairness_audit.py.
const GAP_LIMIT = 0.15;
const pts = (gap: number) => (gap * 100).toFixed(1).replace(/\.0$/, "");

function groupLabel(attr: string, g: string) {
  if (attr === "gender") return ({ F: "Female", M: "Male" } as Record<string, string>)[g] ?? g;
  if (attr === "disability") return ({ Y: "Declared a disability", N: "No declared disability" } as Record<string, string>)[g] ?? g;
  if (attr === "age_band" && g === "55<=") return "55 and over";
  if (attr === "imd_band") {
    const band = /^\d+-\d+$/.test(g) ? `${g}%` : g;
    return band === "0-10%" ? `${band} (most deprived)` : band === "90-100%" ? `${band} (least deprived)` : band;
  }
  return g;
}

export function AboutPage({ audience }: { audience: "mentor" | "student" }) {
  const summary = useAsync(() => api.modelSummary(), []);
  const [cp, setCp] = useState("week_8");
  const card = useAsync(() => api.modelCard(cp), [cp]);
  const sel = summary.data?.find((m) => m.checkpoint === cp);

  // Laid on the same rail grid as the mentor pages: each heading sits in the 272px column, its evidence beside it.
  return (
    <div className="page">
      <div className="cols">
        <h1>About the model</h1>
        <p className="measure" style={{ fontSize: "1.0625rem" }}>
          {audience === "student"
            ? "Your mentor uses a model to decide who to check in with first. You never see its estimate, and your check-in answers are never fed into it. Here is how it works and where it falls short."
            : "A calibrated model estimates each student's chance of not completing the course (fail or withdraw) at three points in the course. It only prompts a supportive human check-in; it decides nothing on its own."}
        </p>
      </div>

      {summary.error && <ErrorNote message={summary.error} retry={summary.reload} />}
      {summary.loading && !summary.data && <Loading what="model results" />}
      {summary.data && (
        <Band id="perf" title="How well it works on students it never saw"
          aside="Trained on the 2013 courses of the Open University Learning Analytics Dataset, tested on the 2014 courses. Pick a checkpoint to see its details below.">
          <TableScroll label="Model results by checkpoint"><table className="chart wrap-head">
            <thead><tr>
              <th scope="col">Checkpoint</th><th scope="col">Model</th><th scope="col" className="num">PR-AUC</th>
              <th scope="col" className="num">Finds (recall)</th><th scope="col" className="num">Right when flagged</th>
              <th scope="col" className="num">Students flagged</th><th scope="col" className="num hide-sm">Did not complete</th>
              <th scope="col" className="num hide-sm">Test students</th>
            </tr></thead>
            <tbody>
              {summary.data.map((m) => (
                <tr key={m.checkpoint} className={m.checkpoint === cp ? "found" : undefined}>
                  <td><button className="btn quiet small" style={{ paddingLeft: 0 }} aria-pressed={m.checkpoint === cp} onClick={() => setCp(m.checkpoint)}>
                    {CHECKPOINT_LABEL[m.checkpoint]} ({pct(m.share_of_course)} of course)</button></td>
                  <td style={{ whiteSpace: "nowrap" }}>{MODEL_NAME[m.model_name] ?? m.model_name}</td>
                  <td className="num">{m.holdout.pr_auc.toFixed(3)}</td>
                  <td className="num">{pct(m.holdout.recall)}</td>
                  <td className="num">{pct(m.holdout.precision)}</td>
                  <td className="num">{pct(m.holdout.flag_rate)}</td>
                  <td className="num hide-sm">{pct(m.holdout.base_rate)}</td>
                  <td className="num hide-sm">{m.holdout.test_rows.toLocaleString("en-IN")}</td>
                </tr>
              ))}
            </tbody>
          </table></TableScroll>
          <p className="note measure" style={{ marginTop: 10 }}>
            The flag is set so that missing a student who needs support counts three times as much as an unneeded
            check-in, so the model flags many students. Mentors work down the list from the highest estimate.
            Demographic attributes (gender, age, region, deprivation band, disability) are not used as inputs.
          </p>
        </Band>
      )}

      {sel && (
        <Band id="cal" title="Do the numbers mean what they say?"
          aside={`${CHECKPOINT_LABEL[cp]}: estimate against what actually happened, 2014 students. Points near the diagonal mean an estimate of 60% really meant about 60 in 100.`}>
          <Calibration m={sel} />
        </Band>
      )}

      {sel && (
        <Band id="tiers" title="What each level meant in 2014"
          aside={`Check-in suggested from an estimate of ${pct(sel.threshold)}; priority from ${pct(sel.priority_prob)}.`}>
          <Tiers m={sel} />
        </Band>
      )}

      {card.data && (
        <Band id="fair" title="Fairness: who gets more false alarms"
          aside={`A false alarm is a check-in suggested for a student who went on to complete. Gaps over ${pts(GAP_LIMIT)} points are flagged.`}>
          <p className="measure" style={{ marginBottom: 14 }}>
            A gap is the largest difference between groups in percentage points, shown with a 95% interval.
            {" "}<FairnessLead fairness={card.data.fairness_holdout_2014 ?? {}} cp={cp} />
            {" "}The model doesn't take these attributes as inputs, but its other inputs still differ between groups,
            so gaps remain. This is why every flag only starts a supportive conversation.
          </p>
          <Fairness fairness={card.data.fairness_holdout_2014 ?? {}} />
        </Band>
      )}

      {card.data && (
        <Band id="limits" title="Limits">
          <ul className="list-bullets measure">
            {(card.data.limitations as string[]).map((l) => <li key={l}>{l}</li>)}
          </ul>
          <p className="note measure" style={{ marginTop: 14 }}>Intended use: {card.data.intended_use}</p>
        </Band>
      )}
    </div>
  );
}

function Band({ id, title, aside, children }: { id: string; title: string; aside?: string; children: ReactNode }) {
  return (
    <section className="cols section" aria-labelledby={id}>
      <div>
        <h2 id={id}>{title}</h2>
        {aside && <p className="note" style={{ marginTop: 8 }}>{aside}</p>}
      </div>
      <div style={{ minWidth: 0 }}>{children}</div>
    </section>
  );
}

function Calibration({ m }: { m: ModelSummary }) {
  const { predicted, observed } = m.holdout.calibration_curve;
  // Left and bottom margins hold the tick labels and axis titles; the right margin keeps "100%" inside the box.
  const W = 380, P = 58, R = 22;
  const x = (v: number) => P + v * (W - P - R);
  const y = (v: number) => W - P - v * (W - P - R);
  return (
    <svg className="calib" viewBox={`0 0 ${W} ${W}`} role="img"
      aria-label={`Calibration at ${CHECKPOINT_LABEL[m.checkpoint]}: points close to the diagonal mean the estimate matches what happened.`}>
      {[0, 0.25, 0.5, 0.75, 1].map((t) => (
        <g key={t}>
          <line x1={x(t)} x2={x(t)} y1={y(0)} y2={y(1)} stroke="var(--rule-soft)" />
          <line x1={x(0)} x2={x(1)} y1={y(t)} y2={y(t)} stroke="var(--rule-soft)" />
          <text x={x(t)} y={y(0) + 18} fontSize="12" textAnchor="middle" fill="var(--ink-2)">{t * 100}%</text>
          <text x={x(0) - 8} y={y(t) + 4} fontSize="12" textAnchor="end" fill="var(--ink-2)">{t * 100}%</text>
        </g>
      ))}
      <line x1={x(0)} y1={y(0)} x2={x(1)} y2={y(1)} stroke="var(--ink-3)" strokeDasharray="4 4" />
      <polyline fill="none" stroke="var(--blue)" strokeWidth="2.5" points={predicted.map((p, i) => `${x(p)},${y(observed[i])}`).join(" ")} />
      {predicted.map((p, i) => <circle key={i} cx={x(p)} cy={y(observed[i])} r="4.5" fill="var(--yellow)" stroke="var(--ink)" strokeWidth="1.5" />)}
      <text x={x(0.5)} y={W - 14} fontSize="12" textAnchor="middle" fill="var(--ink)">Estimate</text>
      <text x={12} y={y(0.5)} fontSize="12" textAnchor="middle" fill="var(--ink)" transform={`rotate(-90 12 ${y(0.5)})`}>Did not complete</text>
    </svg>
  );
}

function Tiers({ m }: { m: ModelSummary }) {
  const tiers: Tier[] = ["priority_checkin", "checkin_suggested", "no_flag"];
  return (
    <TableScroll label="Outcomes by support level"><table className="chart">
      <thead><tr><th scope="col">Level</th><th scope="col" className="num">Students</th><th scope="col" className="num">Did not complete</th></tr></thead>
      <tbody>
        {tiers.map((t) => {
          const o = m.tier_outcomes[t];
          if (!o) return null;
          return (
            <tr key={t}>
              <td><TierMark tier={t} /></td>
              <td className="num">{o.students.toLocaleString("en-IN")}</td>
              <td className="num">{pct(o.did_not_complete / o.students)} <span className="note">({TIER_LABEL[t] === "No flag" ? "missed" : "flagged"})</span></td>
            </tr>
          );
        })}
      </tbody>
    </table></TableScroll>
  );
}

type Group = { n: number; recall: number; fpr: number; reason_excluded: string | null };
type Attr = { groups: Record<string, Group>; fpr_gap: number; fpr_gap_ci95: [number, number]; recall_gap: number; flagged: boolean };

function groupPhrase(attr: string, g: string) {
  if (attr === "gender") return g === "F" ? "female students" : g === "M" ? "male students" : `students recorded as ${g}`;
  if (attr === "disability") return g === "Y" ? "students who declared a disability" : "students who didn't";
  if (attr === "age_band") return `students aged ${g}`;
  return `students in the ${groupLabel(attr, g)} band`;
}

function FairnessLead({ fairness, cp }: { fairness: Record<string, Attr>; cp: string }) {
  const [name, a] = Object.entries(fairness).sort(([, x], [, y]) => y.fpr_gap - x.fpr_gap)[0] ?? [];
  if (!a) return null;
  const groups = Object.entries(a.groups).filter(([, v]) => !v.reason_excluded).sort(([, x], [, y]) => y.fpr - x.fpr);
  if (groups.length < 2) return null;
  const [hi, lo] = [groups[0], groups[groups.length - 1]];
  return <>At {CHECKPOINT_LABEL[cp].toLowerCase()} the largest gap is by {(ATTR[name] ?? name).toLowerCase()}: the false-alarm
    rate is {pct(hi[1].fpr)} for {groupPhrase(name, hi[0])} and {pct(lo[1].fpr)} for {groupPhrase(name, lo[0])}.</>;
}

function Fairness({ fairness }: { fairness: Record<string, Attr> }) {
  const attrs = Object.entries(fairness).sort(([, x], [, y]) => y.fpr_gap - x.fpr_gap);
  return (
    <TableScroll label="False alarms and recall by group"><table className="chart">
      <thead><tr>
        <th scope="col">Group</th><th scope="col" className="num">Students</th><th scope="col" className="num">Finds (recall)</th>
        <th scope="col" className="num">False alarms</th>
      </tr></thead>
      {attrs.map(([name, a]) => (
        <tbody key={name}>
          <tr className={a.flagged ? "found" : undefined}>
            <th scope="rowgroup" colSpan={4} style={{ textTransform: "none", letterSpacing: 0, fontSize: "var(--chart)", color: "var(--ink)", paddingTop: 18 }}>
              {ATTR[name] ?? name} · false-alarm gap {pts(a.fpr_gap)} points (95% interval {pts(a.fpr_gap_ci95[0])} to {pts(a.fpr_gap_ci95[1])})
              {a.fpr_gap > GAP_LIMIT ? ` · over the ${pts(GAP_LIMIT)}-point limit` : ""}
            </th>
          </tr>
          {Object.entries(a.groups).map(([g, v]) => (
            <tr key={g}>
              <td>{groupLabel(name, g)}{v.reason_excluded ? <span className="note"> · {v.reason_excluded}</span> : null}</td>
              <td className="num">{v.n.toLocaleString("en-IN")}</td>
              <td className="num">{pct(v.recall)}</td>
              <td className="num">{pct(v.fpr)}</td>
            </tr>
          ))}
        </tbody>
      ))}
    </table></TableScroll>
  );
}
