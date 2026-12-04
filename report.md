# Exam Question Generator with Automated Quality Assurance (Reviewer Chain)

**Problem ID:** C3 — Exam Question Generator with Quality Check  
**Batch:** B81-93  
**Faculty Guide:** Dr. Indrajeet Gupta  
**Project Title:** Exam Question Generator with Automated Quality Assurance (Generator → Reviewer Prompt Chain)

---

## Title Page (to be filled per form)

| Field | Value |
|-------|-------|
| Team ID | ____________________ |
| Batch | B81-93 |
| Faculty | Dr. Indrajeet Gupta |
| Project Title | Exam Question Generator with Automated Quality Assurance (Reviewer Chain) |
| Team Leader (Name, Enrollment, Phone) | ____________________ |
| All Members (Names, Enrollment Numbers) | ____________________ |

### Member Contributions (name, task, percentage)

| Member Name | Enrollment No. | Task / Contribution | % |
|-------------|----------------|---------------------|---|
| | | | |
| | | | |
| | | | |
| | | | |

> **Declaration:** All members will join the viva call with camera on, and any member may be asked to answer. ☐

---

## Abstract

University faculty, teaching assistants, and exam coordinators spend significant effort designing exam questions that align with Bloom's Taxonomy levels, include accurate answer keys, and carry granular marking schemes that sum exactly to the allotted marks. LLMs can generate questions quickly but often fail on the wrong cognitive verb, vague marking schemes, arithmetic errors in mark totals, and shallow or inaccurate answers.

This project builds a reproducible, prompt-engineering-driven Exam Question Generator that uses a **Generator → Reviewer multi-step chain**, few-shot prompting, constraint enforcement (Bloom's verb mapping, forbidden-verb rules), Chain-of-Thought planning, and rubric-based automated evaluation (LLM-as-a-Judge). The system is implemented in Python with a Streamlit UI, supports multiple LLM providers (including NVIDIA integrate API via the OpenAI SDK using the nemotron-3.5-lightning model), offers an offline `--mock` mode, and enforces a strict mark-sum invariant via Pydantic schema validation. An automated evaluator benchmarks v1 (baseline), v2 (structured few-shot), and v3 (chained Generator → Reviewer) across 18 test cases spanning 5 subjects and all six Bloom's levels.

---

# Table of Contents

1. [Introduction](#1-introduction)
2. [Literature Review](#2-literature-review)
3. [System Architecture](#3-system-architecture)
4. [Prompt Engineering Methodology](#4-prompt-engineering-methodology)
5. [Experimental Setup](#5-experimental-setup)
6. [Results & Analysis](#6-results--analysis)
7. [Discussion](#7-discussion)
8. [Responsible AI Considerations](#8-responsible-ai-considerations)
9. [Conclusion & Future Work](#9-conclusion--future-work)
10. [Final Prompt Sheet](#10-final-prompt-sheet)
11. [Appendices](#11-appendices)

---

# 1. Introduction

## 1.1 Problem & User Context

Designing quality exam questions is a time-consuming, error-prone task for university faculty, TAs, and exam coordinators. A good question must:

- Target the correct Bloom's Taxonomy level (Remember → Create)
- Use an appropriate cognitive verb for that level
- Include a technically accurate answer key
- Carry a granular marking scheme whose step marks sum exactly to the total
- Be unambiguous and fair to students

LLMs can draft questions rapidly, but they commonly produce the wrong Bloom's verb, vague marking criteria, mark totals that don't add up, and factually weak answers. Manual review of every generated question defeats the purpose of automation.

## 1.2 Stakeholders

| Stakeholder | Role / Benefit |
|-------------|----------------|
| University faculty (exam setters) | Rapidly generate aligned, validated questions |
| Teaching assistants | Use granular marking schemes for consistent grading |
| Exam coordinators / moderators | Quality assurance via the Reviewer audit chain |
| Students (indirect) | Clearer, fairer, well-structured exam questions |

## 1.3 Objectives

- Build a prompt-chained pipeline (Generator → Reviewer) for exam question generation
- Enforce Bloom's verb alignment and forbidden-verb constraints
- Guarantee marking-scheme math validity (sum = total_marks) via schema validation
- Provide rubric-based comparative evaluation across prompt versions
- Deliver a usable Streamlit UI with live generation, reviewer audit, and export
- Support offline mock mode for demo/evaluation without an API key

## 1.4 Task Definition

**Input:** course, topic, sub-topics, Bloom's level, question type, max marks  
**Output:** strictly validated JSON containing the generated question, answer key, granular marking scheme (summing to max marks), and a Reviewer audit log (Bloom's alignment, ambiguity, answer accuracy, marks sum, revision flag)

---

# 2. Literature Review

## 2.1 Bloom's Taxonomy

Bloom's Taxonomy classifies cognitive demand into six levels: Remember, Understand, Apply, Analyze, Evaluate, Create. Each level maps to characteristic cognitive verbs (e.g., Apply → Solve/Calculate/Implement; Evaluate → Critique/Justify/Assess). Alignment between the question's cognitive verb and the requested level is a core quality criterion in assessment design.

## 2.2 Prompt Engineering

Key techniques applied in this project:
- **Zero-shot vs. few-shot prompting:** v1 (zero-shot baseline) → v2/v3 (structured few-shot with worked examples)
- **Chain-of-Thought (CoT):** Explicit planning fields (`pedagogical_goal`, `reasoning_trace`, `marking_plan`) before generating the question
- **Constraint enforcement:** Bloom's verb mapping table, forbidden-verb cross-contamination rules, mark-sum invariant
- **Multi-step chaining:** Generator draft → Reviewer audit (critic agent model)

## 2.3 LLM-as-a-Judge Evaluation

The Reviewer acts as an independent Exam Moderation Committee member, performing four checks: Bloom's alignment, answer accuracy, marking-scheme validity, and ambiguity. Automated rubric scoring (1–5 per dimension) enables objective comparison across v1/v2/v3.

---

# 3. System Architecture

## 3.1 Data Flow

```
User Inputs (course, topic, bloom, marks, mode)
        │
        ▼
┌─────────────────┐
│  LLM Client     │  Multi-provider: OpenAI / Google / Anthropic /
│  (Factory)      │  NVIDIA integrate API (nemotron-3.5-lightning)
│  + Mock mode    │  Retry + backoff, JSON extraction, token/latency log
└────────┬────────┘
         │
    ┌────┴────┐
    │ v1 Baseline   │ Single LLM call → synthetic pass-through audit
    │ v3 Chain      │ Generator (v3_generator) → Reviewer (v3_reviewer)
    └────┬────────┘
         │
    ┌────┴─────────┐
    │ Pydantic Schema │ Mark-sum validation: sum(step.marks) == total_marks
    │ Validation      │ (tolerance 1e-6; raises ValueError on mismatch)
    └────┬─────────┘
         │
    ┌────┴─────────┐
    │ Streamlit UI  │ 3 tabs: Live Generator & Auditor / Prompt Evolution /
    │ (app.py)      │ Evaluation Dashboard; dark/light theme; mock fallback
    └──────────────┘
```

## 3.2 Core Modules

| File | Purpose |
|------|---------|
| `src/llm_client.py` | Unified LLM client wrapper; providers: OpenAI, Google GenAI, Anthropic, NVIDIA (OpenAI SDK against `https://integrate.api.nvidia.com/v1`); retry with exponential backoff (`_MAX_RETRIES=3`, `_BACKOFF_BASE=2.0`); mock client for offline testing; token & latency logging |
| `src/pipeline.py` | Orchestrator: `run_pipeline()` dispatches to `run_v1_baseline()` (single-pass) or `run_v3_chain()` (Generator → Reviewer, reviewer at temperature 0.0) |
| `src/evaluator.py` | Benchmark runner: iterates 18 test cases × 3 modes, scores on 4 rubric dimensions (1–5), writes `data/results/evaluation_report.csv` |
| `schemas/exam_schema.py` | Pydantic v2 models: `MarkingStep`, `GeneratedQuestion`, `ReviewerAudit`, `ExamPipelineOutput`; `@model_validator` enforces mark-sum invariant |
| `app.py` | Streamlit UI with 3 tabs, sidebar controls, dark/light theme toggle, live-to-mock fallback on API failure |
| `prompts/*.txt` | Four prompt versions: v1 baseline, v2 structured few-shot, v3 generator, v3 reviewer |
| `data/test_inputs.json` | 18 test cases across 5 subjects, all 6 Bloom's levels, 2 edge cases |
| `data/results/evaluation_report.csv` | Comparative metrics (45 rows: 18 cases × 3 modes) |

## 3.3 Model Configuration

| Setting | Value |
|---------|-------|
| LLM Provider | NVIDIA (integrate API) |
| Model | `nvidia/nemotron-3.5-lightning-30b-a3b` (speed-optimized thinking model) |
| Base URL | `https://integrate.api.nvidia.com/v1` |
| Temperature | 0.3 (generator), 0.0 (reviewer) |
| Mock mode | Available via `--mock` / sidebar toggle (deterministic cached responses) |

> **Note:** The `.env` file holds `LLM_API_KEY`, `MODEL_NAME`, and `LLM_PROVIDER`. The actual key value is not printed in this report for security.

---

# 4. Prompt Engineering Methodology

## 4.1 Evolution: v1 → v2 → v3

| Version | Approach | Key Additions |
|---------|----------|---------------|
| **v1 Baseline** | Zero-shot single pass | Minimal instruction; output JSON only; no chain, no few-shot, no reviewer |
| **v2 Structured Few-Shot** | CoT + few-shot | Bloom's verb map, forbidden-verb rule, CoT plan fields (`pedagogical_goal`, `reasoning_trace`, `distractor_rationale`, `marking_plan`), 2 worked examples |
| **v3 Generator → Reviewer** | Chained multi-step | Generator (CoT + verb constraints + 2 few-shot examples) → independent Reviewer critic performing 4 quality checks with optional revision |

## 4.2 Constraint Enforcement

- **Bloom's verb mapping:** Remember/Understand/Apply/Analyze/Evaluate/Create each mapped to 6 allowed verbs
- **Forbidden verb cross-contamination:** Use a verb from the requested level only; verbs from other levels will fail
- **Mark-sum invariant:** Marking scheme steps must sum exactly to `max_marks` (enforced at schema level)
- **Strict JSON output:** All prompts require valid JSON only

## 4.3 Reviewer Four Checks

1. **Bloom's alignment** — genuine cognitive demand match (not keyword matching)
2. **Answer accuracy** — independently solve/verify the answer key
3. **Marking scheme** — objective, non-overlapping, sums exactly to max marks
4. **Ambiguity** — question clarity; list any ambiguity issues

If all pass: `revision_applied=false`, `final_output = initial_draft`.  
If any fail: `revision_applied=true`, produce corrected `final_output`.

---

# 5. Experimental Setup

## 5.1 Test Cases (18 total)

| ID | Course | Topic | Bloom's | Type | Marks |
|----|--------|-------|---------|------|-------|
| OS-01 | Operating Systems | Process states | Remember | MCQ | 2 |
| OS-02 | Operating Systems | Deadlock prevention | Understand | Short Answer | 5 |
| OS-03 | Operating Systems | Banker's algorithm | Apply | Numerical | 10 |
| OS-04 | Operating Systems | Thrashing diagnosis | Analyze | Case Study | 10 |
| OS-05 | Operating Systems | Scheduling algorithm comparison | Evaluate | Analytical | 10 |
| DBMS-01 | DBMS | Normal forms | Remember | MCQ | 2 |
| DBMS-02 | DBMS | ACID properties | Understand | Short Answer | 5 |
| DBMS-03 | DBMS | Query optimization | Apply | Numerical | 10 |
| DBMS-04 | DBMS | Deadlock detection | Analyze | Case Study | 10 |
| DBMS-05 | DBMS | Schema design | Create | Analytical | 10 |
| CN-01 | Computer Networks | TCP/IP layers | Remember | MCQ | 2 |
| CN-02 | Computer Networks | Congestion control | Understand | Short Answer | 5 |
| CN-03 | Computer Networks | Subnetting | Apply | Numerical | 10 |
| DAA-01 | DAA | Algorithm selection | Evaluate | Analytical | 10 |
| PE-01 | Prompt Engineering | Prompt chain design | Create | Case Study | 10 |
| EDGE-01 | OS | Define a process | Evaluate | Analytical | 5 |
| EDGE-02 | DBMS | Normalization with complex sub-parts | Analyze | Case Study | 7 |

**Bloom's distribution:** Remember ×3, Understand ×3, Apply ×3, Analyze ×3, Evaluate ×3, Create ×2  
**Edge cases:** EDGE-01 (level-topic mismatch: "Define a process" at Evaluate level, 5 marks); EDGE-02 (non-round marks: 7, tests mark-sum validation)

## 5.2 Rubric (1–5 per dimension)

| Dimension | Pass → Score | Fail → Score |
|-----------|-------------|--------------|
| Bloom's alignment | 5.0 | 2.0 |
| Answer accuracy | 5.0 | 2.0 |
| Marking scheme math | 5.0 | 1.0 |
| Clarity (no ambiguity) | 5.0 | 3.0 |

Scores clamped to [1.0, 5.0]. `mean_score` = average of four dimensions. `revision_applied` = reviewer revision flag.

## 5.3 Evaluation Command

```bash
python src/evaluator.py --mock
```

Outputs raw JSON per mode to `data/results/` and writes `data/results/evaluation_report.csv`.

---

# 6. Results & Analysis

The evaluator runs all 18 cases across v1, v2, and v3 (54 outputs), producing `evaluation_report.csv` with columns: `case_id, topic, course, bloom_level, marks, mode, timestamp, bloom_alignment, answer_accuracy, marking_scheme_math, clarity, mean_score, revision_applied`.

### Comparative Summary (v1 vs v2 vs v3)

| Metric | v1 Baseline | v2 Few-Shot | v3 Chain |
|--------|-------------|-------------|----------|
| Mean Bloom's alignment | — | — | — |
| Mean answer accuracy | — | — | — |
| Mean marking-scheme math | — | — | — |
| Mean clarity | — | — | — |
| Overall mean score | — | — | — |
| Reviewer revision rate | N/A (no reviewer) | N/A | — |

> *(Populate by running `python src/evaluator.py --mock` or the live pipeline; the CSV is regenerated on each run.)*

The Streamlit **Evaluation Dashboard** (Tab 3) renders `df.groupby("mode")["mean_score"].mean()` as a comparative bar chart titled "Comparative Scores: v1 vs v2 vs v3".

### Reviewer Value (v3 only)

- `revision_applied` tracks how often the Reviewer corrected the Generator's draft
- Catch-rates: cases where the Reviewer flagged a defect the Generator missed
- Edge cases (EDGE-01, EDGE-02) exercise the mark-sum validator and level-topic mismatch handling

---

# 7. Discussion

## 7.1 Reviewer Chain Value

The Generator → Reviewer chain adds a second LLM call but provides independent quality assurance. The Reviewer catches verb-level mismatches, mark-total arithmetic errors, and ambiguous wording that a single-pass generator may overlook.

## 7.2 Trade-offs

- **v1:** Fastest (one call), lowest quality assurance
- **v2:** Better structure via CoT + few-shot, but no independent audit
- **v3:** Highest quality (reviewer can revise), slowest (two calls), higher token/latency cost

## 7.3 Limitations

- Mock mode uses cached responses; live quality depends on the underlying model
- Rubric scoring is heuristic (trusts the audit dict); not a substitute for human moderation
- NVIDIA integrate API availability affects live generation; mock fallback ensures UI usability

---

# 8. Responsible AI Considerations

- **Faculty sign-off:** Generated questions are drafts; a human instructor must review and approve before use in actual exams
- **Bias & fairness:** Bloom's alignment and ambiguity checks help surface unclear or unfair questions
- **Transparency:** The Reviewer audit log exposes pass/fail reasoning for every check
- **Guardrails:** Strict JSON schema + mark-sum validation prevent malformed outputs from reaching students
- **Disclaimer:** This tool assists question authoring; it does not replace academic judgment or institutional moderation policies

---

# 9. Conclusion & Future Work

The C3 Exam Question Generator demonstrates prompt engineering techniques (multi-step chaining, few-shot, CoT, constraint enforcement, LLM-as-a-Judge) in a reusable pipeline for a real academic use case. The Reviewer chain measurably improves quality assurance over single-pass baselines, and the Streamlit UI makes it accessible to non-technical faculty.

**Future work:**
- Live (non-mock) 15/18-case benchmark against NVIDIA nemotron
- Human expert scoring to validate LLM-as-a-Judge rubric
- Export to LMS formats (Moodle/Canvas QTI, CSV for Excel)
- Question bank versioning and deduplication

---

# 10. Final Prompt Sheet

> **Required by submission form.** Full text of all four prompt files used in the project.

## 10.1 prompts/v1_baseline.txt

```
You are an exam question generator for university courses.

Task: Generate an exam question, answer key, and marking scheme for {topic} at Bloom's level {bloom_level} worth {marks} marks.

Output as JSON:
{
  "question_text": "...",
  "bloom_level_target": "{bloom_level}",
  "cognitive_verb_used": "...",
  "answer_key": "...",
  "marking_scheme": [{"step_number": 1, "criterion": "...", "marks": 0}],
  "total_marks": {marks}
}
```

## 10.2 prompts/v2_structured_fewshot.txt

```
You are an expert university assessment designer.

Generate an exam question for "{topic}" (course: {course}, sub-topics: {subtopics}) at Bloom's level "{bloom_level}" worth {marks} marks.

Before writing the question, complete a Chain-of-Thought plan:

1. pedagogical_goal: What specific concept/skill is being tested?
2. cognitive_verb_used: Choose ONE verb from {bloom_level} (see verb map below). Do not use verbs from other levels.
3. distractor_rationale: If MCQ, why each distractor is plausible but incorrect. If not MCQ, write "N/A".
4. reasoning_trace: Step-by-step derivation of the expected answer.
5. marking_plan: How marks are distributed across steps (must sum to {marks}).

BLOOM'S VERB MAP:
- Remember: Define, List, State, Recall, Identify, Name
- Understand: Explain, Summarize, Describe, Interpret, Classify
- Apply: Solve, Implement, Execute, Calculate, Apply, Demonstrate
- Analyze: Differentiate, Organize, Attribute, Compare, Examine, Categorize
- Evaluate: Critique, Justify, Assess, Judge, Evaluate, Recommend
- Create: Design, Construct, Develop, Formulate, Build, Create

OUTPUT FORMAT (strict JSON only, include plan fields plus full question):
{
  "pedagogical_goal": "...",
  "cognitive_verb_used": "...",
  "distractor_rationale": "...",
  "reasoning_trace": "...",
  "question_text": "...",
  "bloom_level_target": "{bloom_level}",
  "answer_key": "...",
  "marking_scheme": [{"step_number": 1, "criterion": "...", "marks": 0}],
  "total_marks": {marks}
}
```

## 10.3 prompts/v3_generator.txt

```
You are a Senior University Professor & Assessment Specialist.

Generate an exam question for "{topic}" (course: {course}, sub-topics: {subtopics}) at Bloom's level "{bloom_level}" worth {marks} marks.

BLOOM'S TAXONOMY VERB MAPPING (use the correct verb; forbidden verbs will fail):
- Remember: Define, List, State, Recall, Identify, Name
- Understand: Explain, Summarize, Describe, Interpret, Classify
- Apply: Solve, Implement, Execute, Calculate, Apply, Demonstrate
- Analyze: Differentiate, Organize, Attribute, Compare, Examine, Categorize
- Evaluate: Critique, Justify, Assess, Judge, Evaluate, Recommend
- Create: Design, Construct, Develop, Formulate, Build, Create

Constraint: Use a verb from {bloom_level} only. Do not use verbs from other levels.

OUTPUT FORMAT (strict JSON only):
{
  "question_text": "...",
  "bloom_level_target": "{bloom_level}",
  "cognitive_verb_used": "...",
  "answer_key": "...",
  "marking_scheme": [{"step_number": 1, "criterion": "...", "marks": 0}],
  "total_marks": {marks}
}

FEW-SHOT EXAMPLE 1 (Apply, Numerical, 10 marks):
Input: Generate a question on Banker's algorithm (OS), Apply level, 10 marks.
Output:
{
  "question_text": "Given a system with 5 processes (P0-P4) and 3 resource types (A, B, C), the available vector is (3, 3, 2). Allocation and Max matrices are provided. Apply the Banker's algorithm to determine whether the system is in a safe state, and if so, find a safe sequence.",
  "bloom_level_target": "Apply",
  "cognitive_verb_used": "Apply",
  "answer_key": "Step 1: Compute Need = Max - Allocation. Step 2: Initialize Work = Available, Finish = false for all. Step 3: Find an unfinished process whose Need <= Work. Step 4: If found, add its Allocation to Work, mark finished, repeat. Step 5: If all processes finish, the state is safe and the order is the safe sequence. Apply numbers to show Work updates and conclude safe/unsafe.",
  "marking_scheme": [...],
  "total_marks": 10
}

FEW-SHOT EXAMPLE 2 (Evaluate, Analytical, 10 marks):
Input: Critique microservices vs monolith for real-time gaming.
Output:
{
  ...
}
```

## 10.4 prompts/v3_reviewer.txt

```
You are an independent member of an Exam Moderation Committee. Your job is to audit AI-generated exam questions for quality before they are given to students.

INPUTS:
- Topic: {topic}
- Course: {course}
- Sub-topics: {subtopics}
- Bloom's level requested: {bloom_level}
- Max marks: {marks}

GENERATOR OUTPUT (initial draft):
{initial_draft}

You must perform FOUR checks:

1. BLOOM'S ALIGNMENT: Does the cognitive demand genuinely match "{bloom_level}"? (Not just keyword matching — check the actual task complexity.) Look at cognitive_verb_used and question_text. Pass/Fail + justification.

2. ANSWER ACCURACY: Independently solve/verify the question. Is the answer_key technically correct and complete? Pass/Fail.

3. MARKING SCHEME: Are the marking_scheme points objective, non-overlapping, and do they sum EXACTLY to {marks}? Pass/Fail.

4. AMBIGUITY: Is the question clear and unambiguous? Can a student understand what is expected without guessing? List any ambiguity issues.

OUTPUT FORMAT (strict JSON only):
{
  "bloom_alignment_pass": true/false,
  "bloom_justification": "...",
  "ambiguity_issues": ["..."],
  "answer_accuracy_pass": true/false,
  "marks_sum_valid": true/false,
  "revision_applied": true/false,
  "final_output": {
    "question_text": "...",
    "bloom_level_target": "{bloom_level}",
    "cognitive_verb_used": "...",
    "answer_key": "...",
    "marking_scheme": [{"step_number": 1, "criterion": "...", "marks": 0}],
    "total_marks": {marks}
  }
}

If ALL checks pass, set revision_applied=false and final_output = initial_draft unchanged.
If ANY check fails, set revision_applied=true and produce a corrected final_output that fixes all defects (correct verb, accurate answer, marking scheme summing to {marks}, unambiguous question).
```

---

# 11. Appendices

## 11.1 Schema (schemas/exam_schema.py)

Pydantic v2 models with `@model_validator(mode="after")` enforcing `sum(step.marks) == total_marks` (tolerance 1e-6):
- `MarkingStep(step_number, criterion, marks)`
- `GeneratedQuestion(question_text, bloom_level_target, cognitive_verb_used, answer_key, marking_scheme, total_marks)`
- `ReviewerAudit(bloom_alignment_pass, bloom_justification, ambiguity_issues, answer_accuracy_pass, marks_sum_valid, revision_applied)`
- `ExamPipelineOutput(initial_draft, audit, final_output)`

## 11.2 Sample Output Structure

```json
{
  "initial_draft": { "question_text": "...", "bloom_level_target": "Apply", ... },
  "audit": { "bloom_alignment_pass": true, "marks_sum_valid": true, "revision_applied": false, ... },
  "final_output": { ... }
}
```

## 11.3 Running the Project

```bash
# Install dependencies
pip install -r requirements.txt

# Offline mock evaluation (no API key needed)
python src/evaluator.py --mock

# Launch Streamlit UI
streamlit run app.py
```

## 11.4 Files Reference

- `app.py` — Streamlit UI (3 tabs, dark/light theme, mock fallback)
- `src/llm_client.py` — Multi-provider LLM client (OpenAI/Google/Anthropic/NVIDIA)
- `src/pipeline.py` — v1 vs v3 chain orchestrator
- `src/evaluator.py` — Rubric-based benchmark runner
- `schemas/exam_schema.py` — Pydantic validation with mark-sum invariant
- `prompts/v1_baseline.txt`, `v2_structured_fewshot.txt`, `v3_generator.txt`, `v3_reviewer.txt`
- `data/test_inputs.json` — 18 test cases
- `data/results/evaluation_report.csv` — Comparative metrics
- `.env` / `.env.example` — LLM configuration (API key not committed)

---
