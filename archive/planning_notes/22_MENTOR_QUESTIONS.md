# 22 — Questions to Ask the Mentor Before Implementation

Organized so the mentor can answer quickly — most are genuinely yes/no or pick-one, not open-ended asks.

## On scope and direction

1. Are you comfortable with us reformulating the project around **checkpoint-based early-warning prediction** (Week 4 / Week 8 / post-IA style) rather than end-of-semester grade prediction, given this is what actually makes it an "early warning" system rather than a late diagnosis? (See `01`, `12`.)
2. Of the novelty bundle in `11` (temporal formulation, calibration, counterfactual explanations, RAG-grounded recommendation, subgroup fairness audit) — does this direction match what you had in mind by "something novel," or did you have a specific different direction in mind?
3. Is a **public-dataset-only** project (OULAD + UCI dropout dataset) an acceptable final scope if institutional data doesn't come through in time, or is RVCE data a hard requirement for you?

## On institutional data (only relevant if Q3 answer favors pursuing it)

4. If we request an anonymized data extract, who is the right person/office to approach, and roughly how long does that approval process typically take?
5. Would you be comfortable with the specific schema proposed in `03` (attendance, IA marks, previous-semester SGPA, backlog count, LMS engagement — explicitly excluding name, category, religion, exact DOB)? Any fields we should add or remove?
6. Realistically, how many students/one department/how many semesters could such an extract cover?

## On the pilot course for the recommendation module

7. Would you (or another faculty member) be willing to share course materials for one or two pilot courses, so we can build a properly curated resource-recommendation knowledge base rather than relying only on generic OER? (See `18`.)

## On evaluation and demonstration

8. Would you be open to a short, informal usability check — showing a sample explanation/recommendation to a real mentor and/or (with appropriate care) a student — before the final demo, to validate that the XAI and recommendation output actually reads as useful rather than just technically correct? (See `08`, `15`.)
9. For the final demo, is a live web app walkthrough expected, or would a recorded/rehearsed demo plus live Q&A also be acceptable given the integration risk noted in `19`?

## On the GenAI/LLM layer

10. Do you have a view on whether an LLM/RAG explanation-narration layer (`10`) is worth including, given it's explicitly optional and sequenced last in our plan — or would you rather we spend that time deepening the core (e.g., the cross-dataset generalization experiment, `11` candidate #8) instead?

## On publication/CoE framing

11. Is there a specific CoE-affiliated venue, workshop, or internal showcase this work should be shaped toward, which might affect how we scope the "research contribution" framing in `11`/`24`?

## On resourcing

12. Do we have (or can we get) any compute beyond personal laptops (e.g., Colab Pro, a lab machine) — mainly relevant if the team decides to pursue the TabNet/LSTM optional-experimental tier in `06`, which is more comfortably run with GPU access?

---
*Next: `23_REFERENCE_LIBRARY.md` for the consolidated source list backing everything above.*
