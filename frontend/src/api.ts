// Typed client for the FastAPI routes in src/api/app.py.

export type Tier = "priority_checkin" | "checkin_suggested" | "no_flag";
export type InviteStatus = "invited" | "in_progress" | "completed" | "shared" | "urgent";

export interface Driver { feature: string; label: string; value: number | null; contribution: number; share: number; direction: "raises" | "lowers" }
export interface Checkpoint { checkpoint: string; cutoff_day: number; model_name: string; feature_set: string; threshold: number; students: number; presentations: string[]; modules: string[] }
export interface CohortItem {
  key: string; id_student: number; module: string; presentation: string; probability: number; tier: Tier;
  top_drivers: Driver[]; reasons: string[]; checkin: { invite_id: string; status: InviteStatus; followups: number } | null;
}
export interface Cohort {
  checkpoint: string; total: number; tier_counts: Record<Tier, number>; offset: number; limit: number; items: CohortItem[];
  checkin_counts: Record<"none" | InviteStatus, number>;
  urgent: { invite_id: string; student_key: string; created_at: string; followups: number }[];
}
export interface Invite {
  id: string; student_key: string; checkpoint: string; created_at: string; checkin_id: string | null; consented_at: string | null;
  shared_at: string | null; status: InviteStatus; urgent: boolean; followups: number;
}
export interface Lever { label: string; unit: string; step: number; min: number; max: number; value: number; note: string | null }
export interface Student {
  key: string; id_student: number; module: string; presentation: string; checkpoint: string; cutoff_day: number; course_length_days: number;
  probability: number; tier: Tier; threshold: number; drivers: Driver[]; levers: Record<string, Lever>; facts: string[]; invites: Invite[];
}
export interface WhatIf {
  before: { probability: number; tier: Tier }; after: { probability: number; tier: Tier }; delta: number;
  changed_features: Record<string, { before: number; after: number }>; note: string;
}
export interface StudentInvite {
  id: string; status: InviteStatus; checkin_id: string | null; shared: boolean; module: string; presentation: string;
  cutoff_day: number; course_length_days: number; share_of_course: number; facts: string[]; voice: { provider: string; max_seconds: number };
}
export interface Turn { index: number; role: "interviewer" | "student"; text: string; kind: string; source: "text" | "voice"; area: string | null }
export interface CheckinView { id: string; status: "active" | "completed" | "stopped_safety"; questions_asked: number; max_questions: number; turns: Turn[] }
export interface StudentSummary {
  status: string; urgent: boolean; shared: boolean; invite_id: string | null;
  student: { summary: string; summary_source: string; heard: { domain: string; title: string; turn: number; quote: string }[]; next_steps: string[]; support: string };
}
export interface Evidence { turn: number; quote: string }
export interface DomainEntry {
  domain: string; title: string; status: "discussed" | "declined" | "brief" | "not_reached"; concern: "none" | "some" | "clear" | "unknown";
  confidence: "high" | "medium" | "low"; observation: string; evidence: Evidence[]; suggested_step: string;
}
export interface MentorReport {
  invite: Invite; followups: { id: number; created_at: string; action: string; note: string }[];
  visible: "none" | "urgent_only" | "full"; reason?: string;
  report?: {
    header: Record<string, unknown> & { probability?: number; tier?: Tier; top_drivers?: string[]; questions_asked?: number; answers?: number; voice_answers?: number; interviewer?: string; conversation?: string };
    mentor?: { summary: string; focus_domains: string[]; domains: DomainEntry[]; ai_summary: string | null; notes?: string[] };
    urgent: boolean;
    urgent_followup?: { reason: string; detected_by: string; turn: number; student_words: string; action: string[] | string } | null;
    grounding?: { evidence_total: number; evidence_dropped: number; model_quotes: number; model_quotes_verbatim: number };
  };
  transcript?: { index: number; role: string; text: string; source: string }[];
}

export class ApiError extends Error {
  constructor(public status: number, message: string) { super(message); }
}

async function call<T>(path: string, init?: RequestInit): Promise<T> {
  let res: Response;
  try {
    res = await fetch(path, init);
  } catch {
    throw new ApiError(0, "Can't reach the app's server. Check that it is running, then try again.");
  }
  if (!res.ok) {
    let detail = res.statusText;
    try { detail = (await res.json()).detail ?? detail; } catch { /* not JSON */ }
    throw new ApiError(res.status, typeof detail === "string" ? detail : "Something went wrong.");
  }
  return res.json() as Promise<T>;
}

const json = (body: unknown): RequestInit => ({ method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
const qs = (p: Record<string, string | number | undefined | null>) =>
  new URLSearchParams(Object.entries(p).filter(([, v]) => v !== undefined && v !== null && v !== "").map(([k, v]) => [k, String(v)])).toString();

export const api = {
  health: () => call<{ interviewer: { provider: string; model: string | null; available: boolean }; voice: { provider: string; model: string | null } }>("/api/health"),
  checkpoints: () => call<Checkpoint[]>("/api/checkpoints"),
  modelCard: (checkpoint: string) => call<Record<string, any>>(`/api/model-card?${qs({ checkpoint })}`),
  modelSummary: () => call<ModelSummary[]>("/api/model-summary"),
  cohort: (p: { checkpoint: string; module?: string; presentation?: string; tier?: string; checkin?: string; limit?: number; offset?: number }) =>
    call<Cohort>(`/api/mentor/cohort?${qs(p)}`),
  student: (key: string, checkpoint: string) => call<Student>(`/api/students/${encodeURIComponent(key)}?${qs({ checkpoint })}`),
  whatif: (key: string, checkpoint: string, edits: Record<string, number>) =>
    call<WhatIf>(`/api/students/${encodeURIComponent(key)}/whatif`, json({ checkpoint, edits })),
  invite: (student_key: string, checkpoint: string) => call<Invite>("/api/mentor/invites", json({ student_key, checkpoint })),
  invites: (p: { checkpoint?: string; module?: string } = {}) => call<Invite[]>(`/api/mentor/invites?${qs(p)}`),
  mentorReport: (inviteId: string) => call<MentorReport>(`/api/mentor/invites/${inviteId}/report`),
  followup: (inviteId: string, action: string, note: string) => call(`/api/mentor/invites/${inviteId}/followups`, json({ action, note })),
  demoInvites: () => call<{ id: string; student_key: string; checkpoint: string; status: InviteStatus; created_at: string }[]>("/api/invites"),
  studentInvite: (id: string) => call<StudentInvite>(`/api/invites/${id}`),
  start: (id: string) => call<CheckinView>(`/api/invites/${id}/start`, json({ consent: true })),
  checkin: (id: string) => call<CheckinView>(`/api/checkins/${id}`),
  answer: (id: string, text: string, source: "text" | "voice") => call<CheckinView>(`/api/checkins/${id}/answer`, json({ text, source })),
  transcribe: (id: string, audio: Blob) => {
    const form = new FormData();
    form.append("audio", audio, "answer.webm");
    return call<{ text: string; provider: string; seconds: number; audio_seconds: number }>(`/api/checkins/${id}/transcribe`, { method: "POST", body: form });
  },
  summary: (id: string) => call<StudentSummary>(`/api/checkins/${id}/summary`),
  share: (inviteId: string) => call<{ shared: boolean }>(`/api/invites/${inviteId}/share`, { method: "POST" }),
};

export interface ModelSummary {
  checkpoint: string; cutoff_day: number; share_of_course: number; model_name: string; feature_set: string; threshold: number; priority_prob: number;
  holdout: { pr_auc: number; roc_auc: number; brier_calibrated: number; recall: number; precision: number; flag_rate: number; base_rate: number; test_rows: number;
    calibration_curve: { predicted: number[]; observed: number[] } };
  tier_outcomes: Record<Tier, { students: number; did_not_complete: number }>;
}

// ------------------------------------------------------------------ wording shared by screens
export const TIER_LABEL: Record<Tier, string> = {
  priority_checkin: "Priority check-in",
  checkin_suggested: "Check-in suggested",
  no_flag: "No flag",
};
export const STATUS_LABEL: Record<InviteStatus, string> = {
  invited: "Invited",
  in_progress: "In progress",
  completed: "Finished, not shared",
  shared: "Shared",
  urgent: "Contact today",
};
export const CHECKPOINT_LABEL: Record<string, string> = { week_4: "Day 28", week_8: "Day 56", week_12: "Day 84" };
export const pct = (p: number) => `${Math.round(p * 100)}%`;
export const shortId = (key: string) => key.split("-").pop() ?? key;
