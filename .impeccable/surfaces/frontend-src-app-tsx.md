---
version: 1
slug: "frontend-src-app-tsx"
primary_target: "frontend/src/App.tsx"
related_targets: []
---

## Scope

**Mode:** Operate. The mentor and student web app is one product with two roles:
- **Mentor:** cohort chart, student page, reports inbox.
- **Student:** invite, consent, check-in, own summary.
- **Shared:** an "About the model" page that also serves the Review 2 panel.

**Constraints:**
- Projector-legible (WCAG 2.2 AA).
- An interviewer wait of about 8.5 s per answer.
- Students never see model numbers.

## Direction contract

THESIS: The mentor reads a passenger chart at a station. The course is a railway line, checkpoints are stations with yellow boards, and the cohort is the chart for that stop. It refuses the category's sidebar-and-KPI-tile dashboard.

OWN-WORLD:
- **Palette:**
  - chart-white ground #FAFAF7;
  - Indian Railways blue #1F3A7A for the top bar and primary actions;
  - carbon #16181D text;
  - station-board yellow #F5C518 with black lettering for checkpoint boards and the found-row highlighter;
  - signal red #C8102E only for priority marks and urgent plates.
- **Type:** Anek Latin (Ek Type), condensed bold on boards and headings, regular in the UI. Student IDs in system mono.
- **State:** shaped marks (filled dot, hollow ring, dash) and outlined status pills.
- **Surface:** hairline rules, no shadows, 4px radii.

STORY:
1. The mentor picks a station (day 28/56/84), scans the priority rows, and opens one; its row turns yellow.
2. They read the reasons, try a what-if, and invite the student.
3. The student consents, talks, reads their own summary and shares it.
4. The mentor reads the quoted report and records a follow-up.

Urgent stops sit pinned as red plates.

FIRST VIEWPORT:
- **Top bar** (56px, blue): product name, Cohort / Reports / About the model, and the Mentor | Student switch.
- **Route strip** (132px): three yellow boards on a blue line; the active board is the largest.
- **Filter column** (272px): module, tier counts with their marks, check-in status.
- **Chart:** Student (mono) | Support | Main reasons | Check-in | action.
- **Primary actions:** each row's Invite or Open report.

FORM: grounded candidate 5 of 7, Railway Reservation Chart, seed:7ce9b19b750b671c.
- **Raises:**
  - state is never colour alone (Emission Line Rail);
  - one text size in the chart (Timetable Slide Rack);
  - Invite and Share are isolated with a confirm step (Dark Developer Console);
  - one column grid runs through every screen (Crouwel Grid Specimen).
- **Signature interaction:** the route strip is the checkpoint switcher. The new board fills yellow left to right in 200 ms, then the chart reorders in place.

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance

## Open decisions

- How mentors are assigned to students. The demo shows one module presentation.
- Notifications.
