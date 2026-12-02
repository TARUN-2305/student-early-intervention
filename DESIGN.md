---
name: Early-Warning & Check-in
description: A station's passenger chart for the mentor at each course checkpoint, and a calm, private check-in for the student.
colors:
  ground: "#fafaf7"
  surface: "#ffffff"
  ink: "#16181d"
  ink-2: "#474a43"
  ink-3: "#6a6d64"
  rule: "#d9dbd3"
  rule-soft: "#e9eae4"
  blue: "#1f3a7a"
  blue-2: "#2c4c96"
  blue-wash: "#e8edf7"
  yellow: "#f5c518"
  yellow-wash: "#fdf3c4"
  red: "#c8102e"
  red-wash: "#fbe7ea"
  control-edge: "#8e9188"
  board-edge: "#b9bbb3"
  yellow-edge: "#b08900"
  on-blue-text: "#dfe6f5"
  on-blue-muted: "#c9d3ea"
  on-blue-edge: "#8fa1c9"
  scrollbar: "#9a9c94"
typography:
  board-active:
    fontFamily: "'Anek Latin Variable', 'Segoe UI', system-ui, sans-serif"
    fontSize: "2.05rem"
    fontWeight: 800
    lineHeight: 1.1
    letterSpacing: "0.05em"
    fontVariation: "'wdth' 78"
  board:
    fontFamily: "'Anek Latin Variable', 'Segoe UI', system-ui, sans-serif"
    fontSize: "1.25rem"
    fontWeight: 800
    lineHeight: 1.1
    letterSpacing: "0.05em"
    fontVariation: "'wdth' 78"
  display:
    fontFamily: "'Anek Latin Variable', 'Segoe UI', system-ui, sans-serif"
    fontSize: "1.5rem"
    fontWeight: 750
    lineHeight: 1.05
    letterSpacing: "0.005em"
    fontVariation: "'wdth' 82"
  headline:
    fontFamily: "'Anek Latin Variable', 'Segoe UI', system-ui, sans-serif"
    fontSize: "2rem"
    fontWeight: 700
    lineHeight: 1.1
    fontVariation: "'wdth' 86"
  title:
    fontFamily: "'Anek Latin Variable', 'Segoe UI', system-ui, sans-serif"
    fontSize: "1.375rem"
    fontWeight: 700
    lineHeight: 1.2
    fontVariation: "'wdth' 88"
  title-sm:
    fontFamily: "'Anek Latin Variable', 'Segoe UI', system-ui, sans-serif"
    fontSize: "1rem"
    fontWeight: 700
    lineHeight: 1.5
    fontVariation: "'wdth' 100"
  marker:
    fontFamily: "'Anek Latin Variable', 'Segoe UI', system-ui, sans-serif"
    fontSize: "1.05rem"
    fontWeight: 800
    lineHeight: 1.45
    fontVariation: "'wdth' 80"
  brand:
    fontFamily: "'Anek Latin Variable', 'Segoe UI', system-ui, sans-serif"
    fontSize: "1.05rem"
    fontWeight: 700
    letterSpacing: "0.01em"
  body-lg:
    fontFamily: "'Anek Latin Variable', 'Segoe UI', system-ui, sans-serif"
    fontSize: "1.0625rem"
    fontWeight: 400
    lineHeight: 1.45
    fontFeature: "'tnum'"
  body:
    fontFamily: "'Anek Latin Variable', 'Segoe UI', system-ui, sans-serif"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.45
    fontFeature: "'tnum'"
  body-sm:
    fontFamily: "'Anek Latin Variable', 'Segoe UI', system-ui, sans-serif"
    fontSize: "0.9375rem"
    fontWeight: 400
    lineHeight: 1.45
    fontFeature: "'tnum'"
  chart:
    fontFamily: "'Anek Latin Variable', 'Segoe UI', system-ui, sans-serif"
    fontSize: "15px"
    fontWeight: 400
    lineHeight: 1.45
    fontFeature: "'tnum'"
  chart-head:
    fontFamily: "'Anek Latin Variable', 'Segoe UI', system-ui, sans-serif"
    fontSize: "15px"
    fontWeight: 700
    lineHeight: 1.45
    letterSpacing: "0.06em"
  button:
    fontFamily: "'Anek Latin Variable', 'Segoe UI', system-ui, sans-serif"
    fontSize: "0.9375rem"
    fontWeight: 700
    lineHeight: 1.45
  button-sm:
    fontFamily: "'Anek Latin Variable', 'Segoe UI', system-ui, sans-serif"
    fontSize: "0.875rem"
    fontWeight: 700
    lineHeight: 1.45
  note:
    fontFamily: "'Anek Latin Variable', 'Segoe UI', system-ui, sans-serif"
    fontSize: "0.875rem"
    fontWeight: 400
    lineHeight: 1.45
  caption:
    fontFamily: "'Anek Latin Variable', 'Segoe UI', system-ui, sans-serif"
    fontSize: "0.8125rem"
    fontWeight: 400
    lineHeight: 1.45
  pill:
    fontFamily: "'Anek Latin Variable', 'Segoe UI', system-ui, sans-serif"
    fontSize: "0.8125rem"
    fontWeight: 700
    lineHeight: 1.5
    letterSpacing: "0.03em"
  label:
    fontFamily: "'Anek Latin Variable', 'Segoe UI', system-ui, sans-serif"
    fontSize: "0.75rem"
    fontWeight: 650
    lineHeight: 1.45
    letterSpacing: "0.08em"
  mono:
    fontFamily: "ui-monospace, 'Cascadia Mono', Consolas, monospace"
    fontSize: "0.92em"
    letterSpacing: "0em"
rounded:
  none: "0px"
  focus: "2px"
  pill: "3px"
  radius: "4px"
  circle: "50%"
spacing:
  gutter: "32px"
  gutter-sm: "16px"
  rail: "272px"
  rail-pad: "24px"
  section: "28px"
  panel: "20px"
  cell-x: "12px"
  cell-y: "10px"
  narrow-column: "760px"
  measure: "58ch"
  turn-measure: "62ch"
components:
  top-bar:
    backgroundColor: "{colors.blue}"
    textColor: "{colors.surface}"
    typography: "{typography.brand}"
    height: "56px"
    padding: "0 32px"
  top-nav-link:
    textColor: "{colors.on-blue-text}"
    typography: "{typography.body}"
    padding: "0 12px"
  top-nav-link-active:
    textColor: "{colors.surface}"
  role-switch:
    textColor: "{colors.surface}"
    typography: "{typography.note}"
    rounded: "{rounded.radius}"
    padding: "6px 16px"
  role-switch-active:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.blue}"
  route-strip:
    backgroundColor: "{colors.ground}"
    height: "132px"
  station-board:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink-3}"
    typography: "{typography.board}"
    rounded: "{rounded.none}"
    padding: "6px 16px"
  station-board-hover:
    textColor: "{colors.ink}"
  station-board-active:
    backgroundColor: "{colors.yellow}"
    textColor: "{colors.ink}"
    typography: "{typography.board-active}"
    padding: "6px 22px"
  course-stop:
    backgroundColor: "{colors.surface}"
    rounded: "{rounded.circle}"
    size: "20px"
  course-stop-here:
    backgroundColor: "{colors.yellow}"
    rounded: "{rounded.circle}"
    size: "24px"
  button-primary:
    backgroundColor: "{colors.blue}"
    textColor: "{colors.surface}"
    typography: "{typography.button}"
    rounded: "{rounded.radius}"
    padding: "8px 16px"
  button-primary-hover:
    backgroundColor: "{colors.blue-2}"
  button-secondary:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.blue}"
    typography: "{typography.button}"
    rounded: "{rounded.radius}"
    padding: "8px 16px"
  button-secondary-hover:
    backgroundColor: "{colors.blue-wash}"
  button-quiet:
    textColor: "{colors.blue}"
    typography: "{typography.button}"
    rounded: "{rounded.radius}"
    padding: "8px 8px"
  button-quiet-hover:
    backgroundColor: "{colors.blue-wash}"
  button-danger:
    backgroundColor: "{colors.red}"
    textColor: "{colors.surface}"
    typography: "{typography.button}"
    rounded: "{rounded.radius}"
    padding: "8px 16px"
  button-small:
    typography: "{typography.button-sm}"
    padding: "4px 12px"
  input:
    backgroundColor: "{colors.surface}"
    textColor: "{colors.ink}"
    typography: "{typography.body-sm}"
    rounded: "{rounded.radius}"
    padding: "9px 12px"
  filter-option:
    textColor: "{colors.ink}"
    typography: "{typography.body-sm}"
    rounded: "{rounded.radius}"
    padding: "7px 10px"
  filter-option-active:
    backgroundColor: "{colors.surface}"
  status-pill:
    textColor: "{colors.blue}"
    typography: "{typography.pill}"
    rounded: "{rounded.pill}"
    padding: "1px 8px"
  status-pill-completed:
    textColor: "{colors.ink-2}"
  status-pill-shared:
    backgroundColor: "{colors.blue}"
    textColor: "{colors.surface}"
  status-pill-urgent:
    backgroundColor: "{colors.red}"
    textColor: "{colors.surface}"
  tier-mark-priority:
    backgroundColor: "{colors.red}"
    rounded: "{rounded.circle}"
    size: "13px"
  tier-mark-suggested:
    rounded: "{rounded.circle}"
    size: "13px"
  tier-mark-no-flag:
    backgroundColor: "{colors.ink-3}"
    width: "13px"
    height: "2px"
  chart-head:
    textColor: "{colors.ink-2}"
    typography: "{typography.chart-head}"
    padding: "8px 12px"
  chart-cell:
    textColor: "{colors.ink}"
    typography: "{typography.chart}"
    padding: "10px 12px"
  chart-row-hover:
    backgroundColor: "{colors.surface}"
  chart-row-found:
    backgroundColor: "{colors.yellow}"
    textColor: "{colors.ink}"
  chart-row-urgent:
    backgroundColor: "{colors.red}"
    textColor: "{colors.surface}"
  panel:
    backgroundColor: "{colors.surface}"
    rounded: "{rounded.radius}"
    padding: "20px"
  notice:
    backgroundColor: "{colors.surface}"
    rounded: "{rounded.radius}"
    padding: "14px 16px"
  notice-yellow:
    backgroundColor: "{colors.yellow-wash}"
  notice-red:
    backgroundColor: "{colors.red-wash}"
  urgent-plate:
    backgroundColor: "{colors.red}"
    textColor: "{colors.surface}"
    rounded: "{rounded.radius}"
    padding: "18px 20px"
  quote:
    backgroundColor: "{colors.yellow-wash}"
    textColor: "{colors.ink}"
    typography: "{typography.body-sm}"
    padding: "1px 4px"
  turn-student:
    backgroundColor: "{colors.surface}"
    rounded: "{rounded.radius}"
    padding: "10px 14px"
  turn-safety:
    backgroundColor: "{colors.red-wash}"
    rounded: "{rounded.radius}"
    padding: "14px 16px"
  estimate-marker:
    backgroundColor: "{colors.yellow}"
    textColor: "{colors.ink}"
    typography: "{typography.marker}"
    padding: "0 8px"
  focus-mark:
    backgroundColor: "{colors.yellow}"
    size: "10px"
---

# Design System: Early-Warning & Check-in

## Overview

**Creative North Star: "The Reservation Chart"**

The mentor's screen reads like the passenger chart pasted up on a station platform. A blue railway shell runs across the top. Under it the course is drawn as a line, and its checkpoints (day 28, 56 and 84) are stations with yellow boards. Below the line is the chart for that stop: one row per student, one text size, hairline rules, and a mark at the start of each row that shows its state. The student side uses the same paper and the same left edge, but drops the chart for a single readable column: the invitation, the conversation, the summary in their own words, and the choice to share.

The density is a working list, not a dashboard. A busy mentor scans it top to bottom, and a projector at the review has to carry it. Colour works like ink on paper, never like light from a screen. Chart-white paper and carbon text do most of the work. Blue is the railway and every action. Yellow means "you are here" or "look here". Red is the signal that a person must act. Nothing floats: depth comes from rule weight and solid fills, never shadow. There is one authored motion moment: the new station board fills yellow from left to right, then the chart reorders in place. Everything else is a short state change or a calm waiting indicator.

The system is defined against the usual early-warning product, the sidebar-plus-KPI-tile analytics dashboard. There are no tiles, no hero numbers and no side navigation. Navigation is the top bar, and the route strip is the checkpoint switcher.

**Key Characteristics:**
- Chart-white paper (#fafaf7), carbon ink, Indian Railways blue shell, station-board yellow, signal red.
- One condensed variable face, Anek Latin. Its width axis narrows the boards and headings, and running text stays at normal width.
- State is a shape before it is a colour: a dot, a ring or a dash for the tier, and an outlined, dashed or filled pill for check-in progress.
- 15px everywhere inside a chart. Hierarchy comes from weight, case and rule thickness.
- Flat surfaces: hairline rules, 1.5–2px carbon borders, 4px corners at most, no shadows.
- One 272px rail edge that every screen lines up on, for mentors and students alike.

## Colors

The palette is printed rather than lit: off-white paper, near-black ink, and three signal colours borrowed from Indian Railways signage, each with a single job.

### Primary
- **Railways Blue** (#1f3a7a, `--blue`): the 56px top bar, primary and secondary buttons, links, the 3px focus outline, the route line and course line, the hollow "check-in suggested" ring, the "lowers" hatching in the reasons bars, the check-in band of the estimate scale, and the calibration curve.
- **Railways Blue, Lit** (#2c4c96, `--blue-2`): the hover fill for primary buttons only.
- **Blue Wash** (#e8edf7, `--blue-wash`): the hover fill for secondary and quiet buttons.

### Secondary
- **Station-Board Yellow** (#f5c518, `--yellow`): "you are here" and "look here". It fills the active checkpoint board, the row of the student you just opened, the selected checkpoint row and over-limit fairness groups on About, the estimate marker, the current stop on the course line, the focus-area square, a transcript turn reached by a quote link, and text selection. On the blue bar it is also the focus outline and the active-tab underline.
- **Highlighter Wash** (#fdf3c4, `--yellow-wash`): sits under the student's own words wherever they are quoted, and behind the what-if scenario notice.
- **Brass Edge** (#b08900, literal): the border of the yellow-wash notice.

### Tertiary
- **Signal Red** (#c8102e, `--red`): priority, safety and failure. It fills the priority-check-in dot, the "Contact today" pill, the urgent chart row and the urgent plate. It also marks the danger buttons (Call Tele-MANAS, Stop recording), the recording dot, the priority band of the estimate scale, and error text.
- **Signal Wash** (#fbe7ea, `--red-wash`): the background of the safety turn in a check-in and of error notices.

### Neutral
- **Chart White** (#fafaf7, `--ground`): the page, the route strip and the sticky composer.
- **Clean Sheet** (#ffffff, `--surface`): panels, notices, inputs, student answer bubbles, resting boards and the chart-row hover. It is also the white lettering on blue and red.
- **Carbon** (#16181d, `--ink`): body text. It also draws the 2px chart-head rule, the 1.5px borders of notices and student turns, the "raises" bars and the outline of the active board.
- **Pencil Grey** (#474a43, `--ink-2`): secondary text. Labels, notes, chart headers, captions and the "completed" pill use it.
- **Faded Pencil** (#6a6d64, `--ink-3`): lettering on a resting board, the no-flag dash, the centre line of the reasons bars, the calibration diagonal and the dashed "not discussed" concern bar.
- **Hairline** (#d9dbd3, `--rule`): section rules, the rail divider, panel borders, the track behind the estimate scale and the waiting runner.
- **Faint Hairline** (#e9eae4, `--rule-soft`): the rules between chart rows and the calibration grid.
- **Control Edge** (#8e9188, literal): the 1px border of selects, text inputs and textareas. It turns Carbon on hover.
- **Idle Board Edge** (#b9bbb3, literal): the 2px border of a resting station board. It turns Carbon on hover and when active.
- **Pale Blue Lettering** (#dfe6f5, literal): inactive top-bar links.
- **Dimmed Blue Lettering** (#c9d3ea, literal): the "Demo on public OULAD data" note on the bar.
- **Switch Edge** (#8fa1c9, literal): the 1px border of the Mentor | Student switch.
- **Scrollbar Grey** (#9a9c94, literal): the thin scrollbar thumb on Chart White.

Every colour above marked "literal" is a hex value written directly in `styles.css`, not a custom property. The rest are custom properties on `:root`.

### Named Rules
**The Signal Red Rule.** Red marks priority, safety and failure: the priority dot, Contact today, the urgent row and plate, the safety turn, the call and stop buttons, and errors. It is never used for emphasis, branding or decoration.

**The Yellow Means Here Rule.** Yellow fill is position and attention: the board you are viewing, the row you came from, the selected or over-limit row, and the estimate marker. Yellow wash is always the student's own words, or a model scenario that is clearly labelled as one.

**The Blue Is the Railway Rule.** Blue draws the shell, the line and every action. A blue element is either part of the railway or something you can press.

## Typography

**Display Font:** Anek Latin Variable (self-hosted via `@fontsource-variable/anek-latin`, width axis loaded), with fallbacks Segoe UI and system-ui.
**Body Font:** Anek Latin Variable, at its normal width.
**Label/Mono Font:** ui-monospace, Cascadia Mono and Consolas, used only for student IDs.

**Character:** One Indian-made variable sans does two jobs. Narrowed and heavy, it is station-board lettering. At normal width, it is a plain, readable UI voice for students who often read English as a second language. Numerals are tabular everywhere (`font-variant-numeric: tabular-nums` on `:root`), so percentages and counts line up down a chart.

### Hierarchy
- **Board** (800, 1.25rem resting / 2.05rem active, width 78%, +0.05em, line-height 1.1): checkpoint boards on the route strip. On phones it is 1.125rem resting and 1.5rem active, and the word "DAY" is dropped.
- **Display** (750, width 82%, +0.005em, line-height 1.05): the student's words quoted on the urgent plate, set at 1.5rem.
- **Marker** (800, 1.05rem, width 80%): the yellow estimate marker on the estimate scale.
- **Headline** (700, 2rem, width 86%, line-height 1.1, balanced): one h1 per page ("Students at day 56", "Check-in", "About the model").
- **Title** (700, 1.375rem, width 88%, line-height 1.2, balanced): h2 section heads.
- **Title Small** (700, 1rem, normal width, line-height 1.5): h3, and the h2 headings inside the report's context panel.
- **Body Large** (400, 1.0625rem): the interviewer's questions, page ledes, and the student and mentor summaries.
- **Body** (400, 1rem, line-height 1.45): running text. Prose blocks are capped at 58ch by `.measure`, and conversation turns at 62ch.
- **Body Small** (400, 0.9375rem): controls, buttons, filter options, key–value lists, the reasons and what-if grids, the transcript and inline quotes.
- **Chart** (400 cells / 700 uppercase +0.06em headers, 15px via `--chart`): everything inside a `.chart` table.
- **Note** (400, 0.875rem, Pencil Grey): explanations next to numbers, hints and limits.
- **Caption** (400, 0.8125rem): route termini, board captions, "turn N" links and the demo note.
- **Pill** (700, 0.8125rem, +0.03em, uppercase): mentor status pills. Pills on the student side use sentence case at weight 600.
- **Label** (650, 0.75rem, +0.08em, uppercase, Pencil Grey): form field labels, speaker names above conversation turns, transcript role columns, and the area name above each "What we heard" quote.
- **Mono** (0.92em, system mono): student IDs in headings and chart row links, and nothing else.

### Named Rules
**The One Chart Size Rule.** Every cell, header, pill, small button and row link inside a chart is 15px. Weight, case and rule thickness carry the hierarchy, never a second size.

**The Narrow Lettering Rule.** Only boards, headings, the estimate marker and the plate quote use the narrowed width axis (78–88%). Running text, controls and charts stay at normal width.

**The Ruled Numbers Rule.** Numerals are tabular and right-aligned in `.num` columns. Student IDs are the only monospace text.

## Layout

The layout is a fixed shell over a two-column grid. The 56px blue bar holds the product name, the main nav, the demo note and the role switch, with 32px side padding. On the cohort page the 132px route strip runs full width under the bar. Below that, the page splits into a 272px rail (`--rail`, 24px padding and gap, 1px Hairline on its right) and a main column (24px top, 32px sides, 64px bottom). The rail's minimum height fills the viewport below the bar and the strip.

Every other screen keeps the rail's edge:
- **Mentor detail pages** (student, report) use a two-column grid of rail plus 1fr, with a 32px gap. The check-in panel or report context sits in the rail column.
- **About** repeats that grid for each band: the heading and aside sit in the rail column, the evidence beside it.
- **Student pages** use a single 760px column offset by rail + 8px, with 24px side padding. Its reading edge lands on the same vertical line as the mentor chart (304px from the left at 1440 wide).

Sections are separated by a 1px Hairline with 28px of space above and below it. Heading rows put an h1 and its muted context side by side on the baseline, with a 16px gap. Chart cells are padded 10px by 12px, and headers 8px by 12px. Containers are padded 20px for panels, 14px by 16px for notices and 18px by 20px for the plate. Spacing does not use custom properties; the recurring values are recorded in the `spacing` tokens. Smaller vertical gaps (4–28px) are written inline in the page components.

**Breakpoint:** a single step at 900px, used both in CSS and in the `useNarrow` hook.
- The bar wraps: the nav moves to its own horizontally scrolling row, and the demo note is hidden.
- All grids collapse to one column.
- Page padding becomes 20px by 16px, with 48px at the bottom. The narrow student column centres.
- The route strip drops to 112px and loses its termini and captions. The boards show bare day numbers.
- The cohort rail turns into a two-column grid of selects, followed by a wrapping row of filter options, so the chart starts within the first screen.
- Chart columns marked `.hide-sm` drop out. The tier mark appears beside the ID as a shape alone, with its words kept for screen readers.
- Pills wrap their words inside the pill instead of being cut off by the table edge.
- With the action column gone, each row's ID link carries a 2px blue underline, white on the red urgent row, because phones have no hover.
- The report's areas table stacks into one block per area, and each cell gets its own small label.
- Wide tables scroll sideways inside a focusable region instead of widening the page.

## Elevation & Depth

This is a flat system with no shadows at all. Depth and grouping come from rule weight and solid fills, the way a printed chart does it:
- **1px Faint Hairline** between chart rows.
- **1px Hairline** for sections, the rail and panel edges.
- **1.5px** for anything that asks for a decision, carries a person's words or names a state: Carbon on notices, student answers and concern bars, and the text colour on pills.
- **2px Carbon** under chart headers, and around active boards and the estimate marker.
- **3px** for the active tab underline, the focus outline and course stops.
- **Fills** for the strongest weight: a yellow row or board, and a red row or plate.

### Named Rules
**The No-Shadow Rule.** No `box-shadow`, glow or blur anywhere. If something needs to stand forward, give it a heavier rule or a solid fill.

**The Rule-Weight Ladder.** Rules step 1px, then 1.5px, then 2px, then 3px. Heavier means "read this first", and a fill outranks any rule.

## Shapes

The geometry is rectangular and railway-plain. Containers (panels, notices, inputs, buttons, student turns and the urgent plate) have 4px corners. Status pills are 3px. Focus outlines are rounded to 2px. Station boards, chart rows, quote highlights, the estimate marker, the focus-area square and every bar are square-cornered. Only the tier dot and ring, the course stops, the calibration points and the recording dot are circles.

Border style carries meaning as well:
- **Pills:** a dashed border means invited, an outline means in progress or completed, and a solid fill means shared or urgent.
- **Concern bar (22 by 8px):** empty means not raised, half-filled means some difficulty, filled means clear difficulty, and a dashed grey outline means not discussed.
- **Reasons bars:** a solid Carbon bar means the reason raises the estimate. A bar hatched with blue and white diagonal stripes means it lowers it.

The route line is a 6px blue bar with a drawn SVG axis break (two blue slashes) before the final-exam terminus. The course line is 4px with 20px ring stops.

### Named Rules
**The Square Board Rule.** Boards, rows, bars and highlights are never rounded. A 4px corner is the most any container gets.

## Components

### Buttons
Plain and decisive, with a 2px border on every variant, so filled and outlined buttons are the same size.
- **Shape:** gently squared (4px), padded 8px by 16px, Body Small weight 700, with an 8px gap for a leading 18px icon.
- **Primary:** a Railways Blue fill with white text. It hovers to Railways Blue, Lit within 120ms.
- **Secondary:** a white fill with a blue border and blue text. It hovers to Blue Wash.
- **Quiet:** no fill or border, blue text, 8px side padding. It hovers to Blue Wash. Used for Cancel, Not now, Reset and row-level Review and View.
- **Danger:** a Signal Red fill and border, used only for Call Tele-MANAS and Stop recording.
- **Small:** padded 4px by 12px at 0.875rem, or 15px inside a chart.
- **Disabled:** 45% opacity with a not-allowed cursor.
- **Focus:** a 3px Railways Blue outline offset 2px (yellow on the blue bar).

### Chips
- **Status pills:** 3px corners, a 1.5px border in the current text colour, uppercase Pill type, padded 1px by 8px. Invited is dashed blue. In progress is outlined blue. Completed is outlined Pencil Grey. Shared is a solid blue fill. Contact today is a solid red fill with a 14px alert icon. "Not invited" is plain Pencil Grey text with no border. On the student side pills use the student's own wording in sentence case, and the urgent state becomes a Carbon outline rather than a red fill.
- **Filter options (rail):** full-width rows padded 7px by 10px, with a transparent 1px border. On hover they get a Hairline border on white. Pressed options get a Carbon border, a white fill and weight 650. Each row shows the tier mark, its words and a right-aligned count.

### Cards / Containers
- **Corner Style:** 4px.
- **Panel:** a white fill with a 1px Hairline border, padded 20px. It holds the check-in panel on a student page and the report context.
- **Notice:** a white fill with a 1.5px Carbon border, padded 14px by 16px. It holds every confirm step (Invite, Share, consent) and the "not shared" state. The yellow variant (Highlighter Wash with a Brass Edge border) holds a what-if scenario. The red variant (Signal Wash with a red border) holds errors.
- **Urgent Plate:** a solid Signal Red block with white text, padded 18px by 20px. It contains a Title heading, the student's words in Display type, and the action. White secondary buttons on the plate take red text.
- **Shadow Strategy:** none (see Elevation & Depth).

### Inputs / Fields
- **Style:** a white fill with a 1px Control Edge border, 4px corners, padded 9px by 12px, Body Small type. Labels sit above in the Label style with a 6px gap.
- **Hover:** the border turns Carbon.
- **Focus:** the global 3px blue outline offset 2px, with a blue caret.
- **Checkbox and range:** 20px checkboxes and the what-if range sliders both use `accent-color` Railways Blue.
- **Textarea:** resizes vertically. The composer's textarea fills the row beside the Send button.

### Navigation
- **Top bar:** Railways Blue, 56px high. The brand is in white Brand type. Nav links are Pale Blue Lettering and turn white on hover. The current page is white at weight 650 with a 3px yellow underline on the bar's bottom edge (each link spans the bar's full height). Focus on the bar is a yellow outline.
- **Role switch:** a segmented pair with a 1px Switch Edge border and 4px corners. The current role is a white fill with blue bold text.
- **Back link:** a blue underlined link with an 18px chevron, sitting 16px above the page heading.
- **Phone:** the bar wraps and the nav scrolls sideways on its own row (see Layout).

### Route Strip (signature)
The course drawn as a railway line, and the cohort page's checkpoint switcher.
- **Axis:** a 6px blue line, 48px in from each side. Day 0 to day 100 is drawn to scale, then an SVG axis break leads to the final-exam terminus.
- **Stations:** each checkpoint is a button (`aria-pressed`) holding a square board and a caption ("21% of the course · viewing").
- **Resting board:** white, with a 2px Idle Board Edge border and Faded Pencil lettering.
- **Hover:** the border and lettering turn Carbon.
- **Active board:** grows to Board Active size, gets a Carbon border, and fills Station-Board Yellow from left to right. The fill is a `background-size` transition of 200ms on `cubic-bezier(0.16, 1, 0.3, 1)`, and the font size and padding grow on the same curve.
- **Reorder:** the chart waits for the fill to finish (`BOARD_FILL_MS = 200`), then swaps its rows inside a view transition. Each row has its own `view-transition-name`, so rows move to their new places instead of jumping.
- **Course line:** the student page repeats the strip in compact form: a 4px line with 20px ring stops, and the current day as a 24px yellow stop with a Carbon ring.

### The Chart
- **Header:** 15px uppercase at weight 700 in Pencil Grey, with a 2px Carbon rule below.
- **Rows:** 1px Faint Hairline rules. Rows hover to white over 160ms. Numbers are right-aligned. The action column is right-aligned and as narrow as its content.
- **Found row:** a solid yellow fill on the student you just opened. Its reasons text darkens to Carbon.
- **Urgent row:** a solid red fill, white text at weight 650, pinned above every other row until a follow-up is recorded. The student is not repeated lower down.
- **IDs:** each row starts with a mono student ID that links to the student.
- **Main reasons:** at most two short facts with their values, such as "2 of 2 assignments not submitted". Each fact stays whole: a line breaks only at the " · " between facts.
- **Support column:** shown only in the Everyone view. When one level is filtered, every row would repeat it, so its width goes to the reasons.

### Marks, Concern Bars and Reasons
- **Tier marks (13px):** a filled red dot for priority check-in, a hollow 2.5px blue ring for check-in suggested, and a 2px Faded Pencil dash for no flag. The tier's words always follow the mark.
- **Concern bar:** a 22 by 8px box with a 1.5px Carbon border. Empty, half-filled, filled and dashed grey mean not raised, some difficulty, clear difficulty and not discussed.
- **Estimate scale:**
  - A 6px Hairline track with Carbon ticks at the thresholds.
  - The band from check-in suggested to priority is blue, and the band above priority is red.
  - The yellow estimate marker has a 2px Carbon border and a 2px stem.
- **Reasons bars:** a grid of label, track and note. Bars grow from a centre line. Raises is a solid Carbon bar to the right. Lowers is a bar hatched with blue and white diagonal stripes to the left.

### Conversation
- **Interviewer turns:** plain Body Large text at 62ch, under a Label line naming the speaker and the area. They have no bubble.
- **Student answers:** aligned right in a white box with a 1.5px Carbon border and 4px corners.
- **Safety turn:** a Signal Wash box with a 1.5px red border, the danger call button and an Emergency 112 button.
- **Waiting:** a 220 by 4px Hairline track with a 70px blue runner. The runner loops every 1.6s on the system ease, under a plain sentence saying how long the wait takes.
- **Recording:** a red dot that blinks at `steps(2)` every second.
- **Composer:** sticky at the bottom on Chart White, with a 1px Hairline rule above it.

### Quotes and Transcript
- **Quote:** the student's own words on a Highlighter Wash highlight, padded 1px by 4px and cloned across line breaks. CSS adds the curly quotes. A "turn N" caption link follows each quote and jumps to the transcript line.
- **Transcript:** a three-column grid (turn, role label, text) with 4px corners. The turn a quote link points to fills yellow.
- **Focus area:** a 10px yellow square with a Carbon border, followed by the words "Focus area".

### Figures
- **Calibration plot:** hand-drawn inline SVG coloured only with `var()` tokens:
  - a Faint Hairline grid and 12px Pencil Grey tick labels;
  - a dashed Faded Pencil diagonal;
  - a 2.5px blue curve with yellow points outlined 1.5px in Carbon.
- No chart library is used.

## Do's and Don'ts

### Do:
- **Do** keep every cell, header, pill, small button and row link in a chart at 15px (`--chart`). Use a 2px Carbon rule under the header and 1px Faint Hairlines between rows.
- **Do** show every state as a shape, then a word. Tiers are a filled red dot, a hollow 2.5px blue ring and a 2px dash. Pills are dashed for invited, outlined for in progress or completed, and filled for shared or urgent.
- **Do** keep Station-Board Yellow for "here" and "look here": the active board, the found row, the selected row and the estimate marker. Keep Highlighter Wash for the student's own words and labelled model scenarios.
- **Do** line every screen up on the 272px rail: mentor grids use rail plus 1fr, and the student column is offset by rail + 8px.
- **Do** use Railways Blue for every action and link. Focus is a 3px outline offset 2px, blue on paper and yellow on the blue bar.
- **Do** confirm Invite and Share inside a 1.5px Carbon notice in the page flow, with a primary and a quiet button.
- **Do** theme the browser surfaces: yellow selection with Carbon text, a blue caret, a thin #9a9c94 scrollbar, and links with a 3px underline offset that thicken from 1px to 2px on hover.
- **Do** keep motion to the board fill and the in-place reorder (200ms, `cubic-bezier(0.16, 1, 0.3, 1)`), 120–160ms colour changes and calm waiting loops. Set every duration to 0ms under `prefers-reduced-motion`.
- **Do** draw figures as inline SVG using `var()` tokens.

### Don't:
- **Don't** build the analytics dashboard: no KPI tiles, no hero numbers and no sidebar nav. Navigation lives in the 56px blue bar, and the checkpoint switcher is the route strip.
- **Don't** let colour alone carry a state. Every red, blue or yellow state has a shape or a word beside it.
- **Don't** use Signal Red for emphasis, branding or decoration. It marks priority, safety and failure only.
- **Don't** add shadows, glows or blur. Depth is rule weight and fill.
- **Don't** round a container past 4px, and don't round boards, chart rows, quote highlights or bars at all.
- **Don't** set a second text size inside a chart for emphasis. Use weight, as urgent rows do at 650, or a fill.
- **Don't** use the narrowed width axis on running text, controls or charts.
- **Don't** put an uppercase label above a heading as a kicker. The Label style is for form fields, speaker names, transcript roles and the area name above a quote.
- **Don't** use monospace for anything except student IDs.
