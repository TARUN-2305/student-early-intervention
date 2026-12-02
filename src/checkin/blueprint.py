"""What the check-in covers, in what order, and how it opens.

The opening context is written from the student's actual data by fixed templates, never
by an LLM, so the first thing a student reads is accurate and neutral.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Domain:
    id: str
    title: str
    goal: str
    question: str
    probes: tuple[str, ...]


DOMAINS: tuple[Domain, ...] = (
    Domain("routine", "Study routine",
           "how and when the student studies, and whether that routine has changed",
           "Could you walk me through what a typical study week looks like for you at the moment?",
           ("What tends to get in the way of the time you plan for studying?",
            "Has your routine changed since the course started?")),
    Domain("workload", "Workload and deadlines",
           "how manageable the amount of work and the deadlines feel, including other commitments",
           "How are you finding the amount of work and the deadlines so far?",
           ("Is there anything outside the course, like work or family, that competes for your time?",
            "Which deadline feels hardest to meet right now?")),
    Domain("understanding", "Understanding the material",
           "which topics feel clear and which are hard to follow",
           "Which parts of the course feel clear to you, and which feel harder to follow?",
           ("Can you tell me about a topic where you got stuck recently?",
            "What usually helps you when something doesn't make sense?")),
    Domain("motivation", "Motivation",
           "what keeps the student going and whether that has changed",
           "What keeps you going with this course, and has that changed recently?",
           ("What would make the course feel more worthwhile to you right now?",)),
    Domain("wellbeing", "Wellbeing and stress",
           "how the student has been feeling and anything outside coursework that makes studying harder, as they describe it",
           "Outside the coursework itself, how have you been feeling lately? Is anything making it harder to study?",
           ("How are you looking after yourself when things get busy?",)),
    Domain("support", "Support and help-seeking",
           "who or what the student turns to when stuck, and what support they would like",
           "When you get stuck, who or what do you usually turn to for help?",
           ("Is there any kind of support you would find useful that you don't have right now?",)),
)
DOMAIN_BY_ID: dict[str, Domain] = {d.id: d for d in DOMAINS}
DEFAULT_ORDER: tuple[str, ...] = tuple(d.id for d in DOMAINS)

# Which conversation areas a model driver points to (only drivers that RAISE the estimate).
DRIVER_DOMAINS: dict[str, tuple[str, ...]] = {
    "assessments_submitted_count": ("workload",),
    "assessment_submission_rate": ("workload",),
    "has_submitted_assessment": ("workload",),
    "late_submissions_count": ("workload",),
    "mean_submission_delay": ("workload",),
    "mean_assessment_score": ("understanding",),
    "weighted_score_accumulated": ("understanding",),
    "num_of_prev_attempts": ("understanding", "motivation"),
    "studied_credits": ("workload",),
    "total_clicks": ("routine", "motivation"),
    "active_days": ("routine",),
    "clicks_per_active_day": ("routine",),
    "recent_clicks_window": ("routine", "motivation"),
    "activity_trend_ratio": ("motivation", "routine"),
    "days_since_last_activity": ("routine", "motivation"),
    "unique_resources_visited": ("understanding",),
    "clicks_oucontent": ("understanding",),
    "clicks_quiz": ("understanding",),
    "clicks_resource": ("understanding",),
    "clicks_forumng": ("support",),
    "registration_lead_days": ("routine",),
    "pre_course_clicks": ("routine",),
}


def plan_domains(drivers: list[dict[str, Any]] | None, seeded: bool = True) -> list[str]:
    """Order the six domains. Seeded: areas pointed to by risk-raising drivers come first.

    Wellbeing is never the opening topic and support always closes the conversation.
    """
    if not seeded or not drivers:
        return list(DEFAULT_ORDER)
    order: list[str] = []
    for d in sorted(drivers, key=lambda x: -float(x.get("share", 0))):
        if d.get("direction") != "raises":
            continue
        for dom in DRIVER_DOMAINS.get(d.get("feature", ""), ()):
            if dom not in order and dom not in ("wellbeing", "support"):
                order.append(dom)
    for dom in DEFAULT_ORDER:
        if dom not in order and dom not in ("wellbeing", "support"):
            order.append(dom)
    order.insert(min(2, len(order)), "wellbeing")
    order.append("support")
    return order


def _plural(n: int, one: str, many: str) -> str:
    return one if n == 1 else many


def context_points(features: dict[str, Any], drivers: list[dict[str, Any]], limit: int = 3) -> list[str]:
    """Plain, neutral sentences about the signals that raised the estimate, from real values."""
    f = features
    points: list[str] = []
    seen: set[str] = set()

    def add(tag: str, text: str | None) -> None:
        if text and tag not in seen and len(points) < limit:
            seen.add(tag)
            points.append(text)

    for d in sorted(drivers, key=lambda x: -float(x.get("share", 0))):
        if d.get("direction") != "raises":
            continue
        feat = d.get("feature", "")
        due, sub = int(f.get("assessments_due_count", 0) or 0), int(f.get("assessments_submitted_count", 0) or 0)
        if feat in ("assessments_submitted_count", "assessment_submission_rate", "has_submitted_assessment") and due > sub:
            missing = due - sub
            add("submissions", f"{missing} of the {due} {_plural(due, 'assignment', 'assignments')} due so far "
                               f"{_plural(missing, 'has', 'have')} not been submitted yet")
        elif feat in ("mean_assessment_score", "weighted_score_accumulated") and sub > 0:
            add("scores", f"assignment scores so far average about {float(f.get('mean_assessment_score', 0)):.0f} out of 100")
        elif feat in ("late_submissions_count", "mean_submission_delay") and int(f.get("late_submissions_count", 0) or 0) > 0:
            n = int(f["late_submissions_count"])
            add("late", f"{n} {_plural(n, 'assignment was', 'assignments were')} submitted after the deadline")
        elif feat == "days_since_last_activity" and float(f.get("days_since_last_activity", 0)) >= 7:
            add("recency", f"the last activity on the course website was {int(f['days_since_last_activity'])} days ago")
        elif feat in ("activity_trend_ratio", "recent_clicks_window") and float(f.get("activity_trend_ratio", 1)) < 1:
            add("trend", "activity on the course website in the last two weeks is lower than in the first two weeks")
        elif feat in ("total_clicks", "active_days", "clicks_per_active_day", "unique_resources_visited"):
            days = int(f.get("active_days", 0) or 0)
            add("activity", f"the course website shows {days} active {_plural(days, 'day', 'days')} so far")
        elif feat == "num_of_prev_attempts" and int(f.get("num_of_prev_attempts", 0) or 0) > 0:
            add("attempts", "this is not your first attempt at this module")
        elif feat == "studied_credits":
            add("credits", f"you are studying {int(f.get('studied_credits', 0))} credits at the moment")
    return points


def opening_message(points: list[str], first_question: str) -> str:
    intro = ("Hi, thanks for making time for this. This is a short, private check-in about how your course is going. "
             "It is not a test, nothing you say changes any score, and you can skip any question.")
    if points:
        noticed = "; ".join(points)
        context = (f" A few things showed up in your course activity: {noticed}. "
                   "These are not judgements. I'd just like to understand how things are from your side.")
    else:
        context = " I'd like to understand how things are going from your side."
    return f"{intro}{context}\n\n{first_question}"


ACKNOWLEDGEMENTS: tuple[str, ...] = (
    "Thanks, that's helpful.",
    "Thank you for sharing that.",
    "Got it, thanks.",
    "That makes sense, thank you.",
)

CLOSING_MESSAGE = ("Thank you, that's everything for today. I'll put together a short summary for you and a note "
                   "for your mentor, who can follow up with you. Nothing from this conversation changes any score.")
