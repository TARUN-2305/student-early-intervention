# 04. Data Access and Product Feasibility

**Document Classification:** Claude Review Handoff Package (File 4 of 5)  
**Date:** October 15, 2026  
**Project:** AI-Based Intelligent Academic Assistant for Student Performance and Learning Analytics  
**Affiliation:** RVCE–Boston Centre of Excellence in AI Research and Business Solutions (Team 44)  
**Context:** Critical Feasibility & Data Dependency Assessment for Independent Architectural Review  

---

## 1. Executive Feasibility Assessment

The fundamental vulnerability of this project lies in the **complete disconnection between the data our machine learning models require and the data that is realistically accessible in a real higher-education setting**.

1. **The Research Mirage:** The research achieved strong discrimination (PR-AUC $0.825$) because it leveraged the UK Open University's massive, centralized LMS logging system ($10.65\text{M}$ clicks, $173\text{K}$ assessment submissions, and centralized demographic intake).
2. **The Institutional Reality:** In Indian engineering institutions (such as RVCE) and most global collegiate campuses, student academic and behavioral data is fragmented across proprietary, walled ERP systems, departmental Excel files, handwritten attendance registers, and physical lab notebooks. There are **zero open student APIs**.
3. **The User Burden:** If the application cannot automatically pull this data, the only alternative is demanding that the student manually enter their marks, attendance, and study hours. **Students will not do this.** Any workflow dependent on manual, continuous student self-reporting will be abandoned within two weeks.

---

## 2. Comprehensive Academic Data Dependency Matrix

| Academic Data Type | Does Our System Need It? | Where Does It Originate? | Is Live API Access Available? | Does Student Have to Enter It Manually? | Practical Availability & Friction Assessment |
|---|---|---|:---:|:---:|---|
| **Internal Assessment (IA) Marks** | **YES** (Key driver in mock data and OULAD Exp B/D models). | Graded exam papers; recorded by professors in institutional ERP (e.g., Contineo, SAP, Quiklrn). | **NO** | **YES** (Unless institutional admin integrates). | **High Friction:** IA marks are released only 2–3 times per semester, often weeks after tests. Students already know their marks when returned; typing them into an app to be told "you scored low" provides zero novel value. |
| **Assignment Scores & Deadlines** | **YES** (Core feature in OULAD TMA/CMA models). | LMS (Moodle, Google Classroom) or physical assignment submissions. | **NO** | **YES** | **High Friction:** Grading turnaround in Indian colleges is notoriously slow (weeks to months). Entering assignment grades manually is tedious and retrospective. |
| **Classroom Attendance** | **YES** (Primary actionable counterfactual in current UI). | Campus ERP; taken by professors during lecture hours via biometric or paper roll call. | **NO** | **YES** | **Extreme Friction:** Indian engineering students have strict attendance rules (e.g., $75\%$ or $85\%$ mandatory cutoff). Students view attendance tracking as a chore. Manual attendance logging apps suffer from $>80\%$ churn after 14 days. |
| **Semester Examination Results (SGPA/CGPA)** | **YES** (Used in baseline UCI and OULAD models). | Controller of Examinations; published on university website or result portal. | **NO** | **YES** | **Zero Early-Warning Utility:** SGPA is only published months after the semester finishes. Using prior SGPA provides only a static background proxy; using current SGPA causes severe temporal data leakage. |
| **LMS Clickstream / Activity Logs** | **YES** (Essential for OULAD Exp C and Exp D models; 10.65M clicks). | Web server clickstream logs (Moodle, Canvas, Blackboard). | **NO** | **IMPOSSIBLE** | **Complete Deadlock:** A student cannot manually enter their own web clickstream logs. Furthermore, in-person Indian engineering colleges do not conduct teaching predominantly through LMS clicks—learning happens in physical lecture halls and offline study. |
| **Syllabus & Course Structure** | **YES** (Needed for educational recommendations). | University syllabus PDF files; academic board regulations. | **NO** (Only static public PDFs). | **NO** (Developer must curate). | **Moderate Friction:** Requires continuous developer maintenance to scrape or parse disparate course codes, scheme revisions, and autonomous syllabi. |
| **Family / Socioeconomic Data (IMD, Parental Income, Fees)** | **YES** (Used in UCI Dropout and OULAD Exp A models). | Student admissions office, financial aid cell, accounting. | **NO** | **YES** | **Ethically & Legally Unacceptable:** Demanding an Indian college student disclose family income deciles, father's education, or tuition fee default status to receive academic study advice violates dignity and invites DPDPA Section 9 regulatory penalties. |

---

## 3. The Structural Mismatch: OULAD vs Real Student Life

The research phase treated OULAD as a generic benchmark. However, the operational assumptions embedded in OULAD are fundamentally incompatible with real collegiate student life:

```
┌─────────────────────────────────────────────────┬─────────────────────────────────────────────────┐
│           OULAD Operating Assumptions           │            Real Collegiate Reality (RVCE)       │
├─────────────────────────────────────────────────┼─────────────────────────────────────────────────┤
│ Distance-learning university (100% online).     │ Campus-based, synchronous in-person lectures.   │
│ Every interaction is captured as a server click.│ Learning happens offline, in textbooks & labs.  │
│ Coursework submitted through centralized VLE.   │ Submissions on paper, Google Forms, or portals. │
│ Demographic intake captured at national level.  │ Private personal data not accessible via APIs.  │
│ Predicts terminal dropout/withdrawal.           │ Students rarely drop out; they fail exams,      │
│                                                 │ get backlogs, or struggle with specific topics. │
└─────────────────────────────────────────────────┴─────────────────────────────────────────────────┘
```

### Why OULAD Clickstreams Cannot Be Operationalized:
1. In a campus environment, a student who spends 8 hours studying an engineering textbook, solving circuit problems on paper, or discussing code in the lab produces **zero clicks**.
2. A student who leaves a Moodle tab open while browsing social media produces high click counts.
3. Therefore, clickstream tracking is both **technically inaccessible** (no campus LMS feeds data to third-party student tools) and **pedagogically misleading** in an in-person undergraduate setting.

---

## 4. The User Experience Mismatch: Who Is the App Actually For?

Let us trace the actual experience of a student interacting with the current application:

1. **How does the student get their profile?**
   - In the current app: They cannot. The app only lists 20 hardcoded students on a faculty dashboard.
   - In an imaginary deployment: The student opens the app.
2. **What data must they provide?**
   - They must type in their IA1 score, attendance percentage, number of approved units, and previous grades.
3. **What does the app tell them?**
   - It computes a probability: *"Your risk score is 74.0% (High Risk)."*
   - It shows TreeSHAP: *"Top factor: Internal Assessment 1 Below Median (42%)."*
   - It shows a counterfactual: *"Attending the next 6 lectures brings attendance from 68% to 80%."*
   - It shows two NPTEL links for Data Structures.
4. **The Student's Reaction:**
   - *"I already know I failed IA1—I was there when the professor handed back the test."*
   - *"I already know I skipped class—I don't need an AI to tell me $68\% < 75\%$."*
   - *"Telling me my failure probability is $74\%$ just stresses me out; it doesn't teach me how to solve the dynamic programming problem on tomorrow's test."*
   - *"The two YouTube links are public NPTEL videos I could have found on Google in 5 seconds."*
5. **The Verdict:** The application provides **diagnostic judgment without pedagogical assistance**. It tells the student *that* they are in trouble, but does not actively help them *escape* trouble.

---

## 5. Explicit Product Constraints for the Upcoming Review

As mandated for Claude's architectural evaluation, the following constraints define the boundaries of any future product direction:

1. **Student as the Sole Primary Stakeholder:**
   - The product must directly serve the learner, not the institutional administration or faculty mentor.
2. **Solve a Specific, Acute Pain Point:**
   - Must address a daily or weekly friction point in student life (e.g., preparing for an imminent evaluation, synthesizing dense technical material, unblocking a specific concept, practice under time pressure).
3. **Zero Dependence on Inaccessible Institutional Data:**
   - Must not require campus ERP API integrations, LMS administrative access, or institutional partnership agreements.
4. **Zero Reliance on Manual Student Self-Reporting:**
   - Must not require students to enter grades, maintain attendance trackers, log study minutes, or update syllabus progress.
5. **No New Data-Collection Exercises:**
   - No campus surveys, student interviews, synthetic dataset generation, or manual data gathering as prerequisites.
6. **High-Value AI Engineering:**
   - Must demonstrate genuine modern AI engineering (e.g., reasoning, multimodal synthesis, intelligent interaction), rather than a basic tabular model attached to a static web form.
7. **Complete Willingness to Break Away:**
   - Open to discarding the current tabular prediction pipeline, OULAD dataset dependencies, and FastAPI dashboard if they do not serve a compelling student product.
