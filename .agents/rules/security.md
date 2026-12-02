# Privacy, Safety & Secrets

## Data

- OULAD is public and anonymised. Display students as `id_student` + module/presentation, never invented names.
- The project uses **no real RVCE student data**. Deploying at a college would need verifiable consent under India's DPDPA 2023. Under-18s count as children (Section 9) and need verifiable parental consent before any profiling.
- Check-in transcripts are stored only in the local SQLite database, for demo purposes.

## Check-in safety

- A consent screen comes before every check-in. It says what is asked and stored, that it is not a diagnosis, and that answers do not change the risk score.
- A crisis check runs on every student turn: a deterministic phrase list plus an LLM check. On a trigger, the check-in stops, shows the helpline and the mentor contact, and flags the report "urgent human follow-up".
  - Helpline numbers must come from an official source (Tele-MANAS) and be re-verified before any demo.
- No diagnosis language, no medical advice, and no emotion inference from voice.

## External APIs (Groq, Sarvam, Gemini)

- They are off by default and switched on per provider through settings.
- Only synthetic or demo data is sent to them. Simulated personas are allowed; real student data is not.
- Keys come from `.env` and are never logged, echoed or committed. `.env` is git-ignored.

## UI language

Use "check-in suggested" and "priority check-in", never "high-risk student", "failing" or "defaulter". Students see their own view only. The mentor view is for human follow-up, not for automated decisions.
