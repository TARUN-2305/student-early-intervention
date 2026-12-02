# Security, Privacy & DPDPA Compliance Rules

This rule defines privacy constraints, data minimization policies, and legal boundaries for student analytics under India's Digital Personal Data Protection Act (DPDPA 2023) and 2025 Rules.

---

## 1. DPDPA 2023 / 2025 Regulatory Principles

- **Section 9 (Children's Personal Data):**
  - Anyone under 18 years old is legally defined as a child under Indian law.
  - Tracking, behavioural monitoring, or profiling of children that causes detrimental effects is explicitly prohibited without verifiable parental consent.
  - If freshman cohorts include 17-year-old students, institutional data ingestion must either verify adult status ($\ge 18$) or exclude minor students until verifiable consent is documented.
- **Data Minimization:**
  - Collect and store only the minimal technical features required for the statistical early-warning model.
  - Do NOT collect: Student Names, Real Roll Numbers / Registration IDs, Exact Date of Birth, Physical Home Address, Caste/Religion/Community categories, or Family Financial Identifiers.
- **Pseudonymization:**
  - All records must use synthetic or salted one-way hashed pseudonyms (`student_id` = UUIDv4 / SHA-256 hash). Mapping keys must reside in a separate restricted vault not accessible by the ML analytics pipeline.

---

## 2. API & Secrets Management

- **Zero Plaintext Secrets:**
  - Never hardcode API keys (e.g., Gemini API keys), database credentials, or secret tokens in source code, notebooks, or git commits.
  - Load all sensitive configurations from environment variables via Pydantic `BaseSettings` (`.env` file excluded via `.gitignore`).
- **External AI Boundary Protection:**
  - When invoking external LLM APIs for explanation narration or study plan drafting, NEVER transmit PII or raw student identifiers in prompt payloads.
  - Prompts must contain only anonymized abstract metrics (e.g., "Course: Data Structures; Contributor: Internal Assessment 1 score is 20% below class median").

---

## 3. Supportive Positioning & Tone Controls

- **Non-Stigmatizing UI Language:**
  - In student-facing interfaces, NEVER display terms such as "Failing Student", "Defaulter", "High Risk Dropout", or red alarm banners.
  - Use supportive developmental language: "Recommended Learning Priorities", "Academic Focus Area", "Opportunities for Progress".
- **Human-in-the-Loop Mandate:**
  - Automated flags trigger mentor check-ins; they NEVER trigger automated academic probation, disqualification, or scholarship reduction.
