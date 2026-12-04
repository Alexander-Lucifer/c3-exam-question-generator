# Slide Map — Exam Question Generator with Automated Quality Assurance (Problem ID: C3)

**Intended use:** Feed this file to Gemini (or similar) to generate a polished PowerPoint/Google Slides deck. Each slide block below specifies: title, key bullets (3–6), speaker notes, and suggested visual.

**Course / Batch / Faculty:** B81-93 | Dr. Indrajeet Gupta | Team ID: __________

---

## Slide 1 — Title Slide

**Title:** Exam Question Generator with Automated Quality Assurance  
**Subtitle:** Generator → Reviewer Prompt Chain with LLM-as-a-Judge Evaluation  
**Problem ID:** C3  
**Batch:** B81-93  
**Faculty Guide:** Dr. Indrajeet Gupta  
**Team:** [Team Leader Name, Enrollment No., Phone] • [Member 2] • [Member 3]

**Key bullets:**
- Bloom's Taxonomy–aligned exam question generation
- Multi-step Generator → Reviewer prompt chain
- Rubric-based automated quality evaluation (LLM-as-a-Judge)
- Streamlit UI with live generation, prompt evolution, and dashboard

**Speaker notes:** Open with the problem: faculty spend hours designing questions that hit the right Bloom's level with correct answer keys and mark totals that add up. This project automates that with a quality-assured prompt chain.

**Suggested visual:** Title card with university logo, project name centered, team/batch/faculty footer. Decorative Bloom's Taxonomy pyramid icon.

---

## Slide 2 — Problem Statement & Motivation

**Title:** Why Automate Exam Question Generation?

**Key bullets:**
- Manually designing Bloom's-aligned questions is time-intensive for faculty
- LLMs generate quickly but often use the wrong cognitive verb
- Marking schemes frequently have vague criteria or mark totals that don't sum
- Answer keys can be shallow or technically inaccurate
- No built-in quality check before questions reach students

**Speaker notes:** Pain points: wrong Bloom's verb (e.g., "Define" for an Apply-level question), arithmetic errors in mark totals, ambiguous wording. Stakeholders: university faculty, TAs, exam coordinators. Indirect beneficiaries: students get fairer, clearer questions.

**Suggested visual:** Split panel — left side "Manual process" (pain icons), right side "Automated generator" (checkmark icons). Arrow showing problem → solution.

---

## Slide 3 — Objectives & Scope

**Title:** Objectives & Scope

**Key bullets:**
- Generate exam questions aligned to a target Bloom's Taxonomy level
- Produce technically accurate answer keys with granular marking schemes
- Enforce mark-sum invariant: marking_scheme marks must equal total_marks
- Add a Reviewer audit step to catch defects before final output
- Evaluate across multiple prompt versions with a 1–5 rubric
- Deliver a Streamlit UI for live generation and evaluation dashboard

**Out of scope:** Full LMS integration, automated paper assembly, human grading of student answers.

**Speaker notes:** Core objective is quality assurance, not just generation. The Reviewer chain is the differentiator — it audits and revises. Scope is question generation + QA, not end-to-end exam administration.

**Suggested visual:** Two-column layout: Objectives (checked list) vs Out of Scope (crossed list).

---

## Slide 4 — System Architecture

**Title:** System Architecture

**Key bullets:**
- User inputs: topic, course, subtopics, Bloom's level, marks, mode
- Multi-provider LLM client (OpenAI / Google / Anthropic / NVIDIA) with retry + token logging
- Pipeline: v1 baseline (single-pass) or v3 Generator → Reviewer chain
- Pydantic schema validation enforcing mark-sum invariant
- Streamlit UI: 3 tabs — Live Generator, Prompt Evolution, Evaluation Dashboard

**Speaker notes:** Data flow: user input → LLM client → pipeline (v1 or v3) → schema validation → Streamlit UI. NVIDIA nemotron-3.5-lightning via integrate API is the default live provider; `--mock` mode works offline.

**Suggested visual:** Horizontal flow diagram: Inputs → LLM Client → Pipeline (v1/v3) → Pydantic Validation → Streamlit UI (3 tabs). Color-code v1 vs v3 branches.

---

## Slide 5 — Prompt Engineering Methodology (v1 → v2 → v3)

**Title:** Prompt Engineering Evolution

**Key bullets:**
- **v1 Baseline:** zero-shot, single prompt, Chain-of-Thought plan fields
- **v2 Structured Few-Shot:** added verb map constraints + two worked few-shot examples
- **v3 Generator → Reviewer:** multi-step chain; independent Reviewer audits draft on 4 checks
- Techniques: role prompting, constraint enforcement, CoT planning, few-shot, LLM-as-a-Judge
- v3 can revise: if any check fails, produces corrected final_output

**Speaker notes:** Progression from simple to robust. v1 has no quality gate. v2 adds structure and examples. v3 adds the Reviewer — an independent moderation committee persona that audits bloom alignment, answer accuracy, marks-sum validity, and ambiguity, then revises if needed.

**Suggested visual:** Three stacked boxes (v1, v2, v3) with arrows showing added layers: few-shot examples, verb constraints, Reviewer audit, revision loop.

---

## Slide 6 — The Four Prompts (Final Prompt Sheet)

**Title:** Final Prompt Sheet

**Key bullets:**
- `prompts/v1_baseline.txt` — zero-shot baseline with CoT plan fields
- `prompts/v2_structured_fewshot.txt` — few-shot with Bloom's verb map + 2 examples
- `prompts/v3_generator.txt` — Generator prompt (strict JSON, verb map constraint)
- `prompts/v3_reviewer.txt` — Reviewer prompt (4 checks: bloom, accuracy, marks sum, ambiguity)
- Full prompt text reproduced in `report.md` Chapter 10 for Gemini document generation

**Speaker notes:** This slide condenses the prompt sheet. All four prompt files are version-controlled under `prompts/`. The full verbatim text is in `report.md` so Gemini can render them into the final report document.

**Suggested visual:** Four numbered cards, one per prompt file, each with a 1-line purpose and file path. Optional code-block-style visual for the JSON output format.

---

## Slide 7 — Experimental Setup

**Title:** Experimental Setup

**Key bullets:**
- 17 test cases across 6 courses: Operating Systems, DBMS, Computer Networks, DAA, Prompt Engineering
- Bloom's levels: Remember → Create; marks from 2 to 10
- 3 evaluation modes: v1 baseline, v2 few-shot, v3 Generator → Reviewer chain
- 4 rubric dimensions scored 1–5: bloom_alignment, answer_accuracy, marking_scheme_math, clarity
- Live provider: nemotron-3.5-lightning-30b-a3b via NVIDIA integrate API
- Offline `--mock` mode for reproducible testing without an API key

**Speaker notes:** Each case runs through all 3 modes. Results written to `data/results/evaluation_report.csv` (one row per case × mode). The mock client returns deterministic realistic outputs so evaluation is reproducible.

**Suggested visual:** Table snapshot of test_inputs.json (case id, course, topic, bloom level, marks) plus a rubric dimension legend.

---

## Slide 8 — Results & Analysis

**Title:** Results & Analysis

**Key bullets:**
- Comparative mean scores across v1 / v2 / v3 for all 4 rubric dimensions
- v3 Generator → Reviewer chain shows highest marking_scheme_math (mark-sum validity)
- Reviewer catch-rate: percentage of cases where revision_applied = true
- CSV evidence: `data/results/evaluation_report.csv` (case × mode rows)
- Mock evaluation populates the same CSV for offline demonstration

**Speaker notes:** Point to the CSV as ground truth. v3's reviewer catches mark-sum and verb mismatches that v1/v2 pass through unchecked. Mean score is the average of the 4 dimensions.

**Suggested visual:** Grouped bar chart (v1 vs v2 vs v3) for each rubric dimension; or a line chart of mean score across modes. Reference the CSV path.

---

## Slide 9 — Reviewer Chain Value

**Title:** Reviewer Chain Value (LLM-as-a-Judge)

**Key bullets:**
- Independent Reviewer persona audits the Generator's draft
- 4 checks: Bloom's alignment, answer accuracy, marking-scheme validity, ambiguity
- On any failure: revision_applied = true, corrected final_output produced
- On all-pass: revision_applied = false, initial_draft passed through unchanged
- Demonstrates LLM-as-a-Judge pattern for automated quality assurance

**Speaker notes:** The Reviewer is the quality gate. It independently solves/verifies the question, checks the mark arithmetic, and flags ambiguity. This is the core novelty over a single-pass generator.

**Suggested visual:** Flow: Generator draft → Reviewer (4 checks) → branch: all pass → output unchanged / any fail → revision → corrected final_output. Include revision rate stat.

---

## Slide 10 — Responsible AI & Guardrails

**Title:** Responsible AI Considerations

**Key bullets:**
- Faculty sign-off required before any generated question is used in a real exam
- LLM output is a draft, not a final assessment — human-in-the-loop
- Transparency: full prompt text and audit log exposed in UI and report
- Bias/misalignment risk: Reviewer can still err; not a substitute for faculty judgment
- No API keys committed; `.env` excluded from version control (see `.env.example`)

**Speaker notes:** Emphasize human-in-the-loop. The system assists faculty; it does not replace them. Guardrails include schema validation, reviewer audit, and explicit disclaimer that output needs faculty review.

**Suggested visual:** Shield/checklist graphic with items: Faculty sign-off, Human-in-the-loop, Transparent prompts, Schema validation, No committed secrets.

---

## Slide 11 — Live Demo Walkthrough (Streamlit UI)

**Title:** Live Demo — Streamlit UI (3 Tabs)

**Key bullets:**
- Tab 1: Live Generator & Auditor — pick course/topic/bloom/marks, generate v1 or v3, view audit
- Tab 2: Prompt Evolution — compare v1 vs v2 vs v3 outputs side by side
- Tab 3: Evaluation Dashboard — view rubric scores and mean scores from CSV
- Dark/light theme toggle
- Live-to-mock fallback when NVIDIA API is unavailable

**Speaker notes:** Walk through generating one question live (v3 chain), showing the Reviewer audit JSON. Then switch tabs to show the evolution comparison and the evaluation dashboard. Mention mock fallback keeps the demo resilient.

**Suggested visual:** Screenshot mockup/wireframe of the Streamlit app with 3 tabs labeled, theme toggle in header, and a sample generated question card.

---

## Slide 12 — Conclusion & Future Work

**Title:** Conclusion & Future Work

**Key bullets:**
- Delivered a reproducible, prompt-engineering-driven exam generator with QA chain
- Generator → Reviewer chain + rubric evaluation addresses real faculty pain points
- Mark-sum invariant and Bloom's verb constraints enforced via schema + prompts
- Future: LMS integration, auto paper assembly, batch PDF export, A/B prompt testing

**Speaker notes:** Summarize impact: faster, more consistent question generation with built-in quality checks. Future work expands beyond single-question generation to full paper assembly and export.

**Suggested visual:** Roadmap arrow: Delivered (now) → Future phases (LMS, PDF export, batch testing).

---

## Slide 13 — Q&A / Team Contributions

**Title:** Q&A & Team Contributions

**Key bullets:**
- Open floor for questions
- Contributions table: Member Name | Enrollment No. | Task / Contribution | %
- Declaration: all members join viva with camera on ☐
- Batch B81-93 | Faculty: Dr. Indrajeet Gupta | Problem ID: C3

**Speaker notes:** Invite questions from the panel. Walk through each member's contribution percentage (to be filled per form). Confirm camera-on declaration for viva.

**Suggested visual:** Contributions table (name, enrollment, task, %) plus Q&A icon and declaration checkbox.

---

## Footer notes for Gemini (deck build)

- Use a clean academic/professional template; consistent title bar and slide numbers.
- Keep bullets concise (the speaker notes carry the detail).
- Insert real screenshots from the Streamlit app on Slide 11 if available.
- Do NOT include any actual API key values; reference `.env.example` only.
- Placeholders (Team ID, member names/enrollment/phone, contribution %) to be filled by the team before submission.
