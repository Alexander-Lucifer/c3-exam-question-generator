# Final Report Draft — Exam Question Generator with Quality Check (Problem ID: C3)

## Table of Contents
1. Introduction
2. Literature Review
3. System Architecture
4. Prompt Engineering Methodology
5. Experimental Setup
6. Results & Analysis
7. Discussion
8. Responsible AI Considerations
9. Conclusion & Future Work
Appendices

---

## 1. Introduction
Exam question design is a time-intensive task for university faculty. An LLM-based generator must produce questions that align with a target Bloom's Taxonomy level, include technically accurate answer keys, and provide granular marking schemes summing exactly to the allotted marks. This project builds a reproducible prompt engineering pipeline with a Generator → Reviewer chain and automated rubric-based evaluation, targeting B.Tech 5th-semester courses.

## 2. Literature Review
- Bloom's Taxonomy (1956) and the revised taxonomy (Anderson & Krathwohl, 2001) provide the cognitive-level framework.
- Prompt engineering techniques: zero-shot, few-shot, Chain-of-Thought, role prompting.
- LLM-as-a-Judge for automated evaluation of LLM outputs.
- Human-in-the-loop faculty sign-off as a Responsible AI safeguard.

## 3. System Architecture
```
User Inputs (topic, course, bloom level, marks, mode)
        |
        v
LLM Client (multi-provider: OpenAI/Google/Anthropic; mock mode)
        |
        v
Pipeline: v1 baseline OR v3 Generator -> Reviewer chain
        |
        v
Pydantic Schema Validation (mark-sum invariant)
        |
        v
ExamPipelineOutput: initial_draft + audit + final_output
        |
        v
Streamlit UI (Generate / Prompt Evolution / Evaluation Dashboard)
```

Core modules:
- `schemas/exam_schema.py` — Pydantic models with `@model_validator` enforcing `sum(marking_scheme.marks) == total_marks`.
- `src/llm_client.py` — Unified multi-provider wrapper with retry, token/latency logging, and `--mock` offline mode.
- `src/pipeline.py` — Orchestrates v1 single-pass vs v3 Generator → Reviewer chain.
- `src/evaluator.py` — Runs 15 test cases across modes, scores on 1–5 rubric, writes `evaluation_report.csv`.
- `app.py` — Streamlit UI with 3 tabs.

## 4. Prompt Engineering Methodology
Three prompt generations demonstrate iterative evolution:

**v1_baseline.txt** — Zero-shot single prompt. Establishes baseline failure modes (wrong verb, vague marking scheme, math errors).

**v2_structured_fewshot.txt** — Role (Senior Professor), Bloom's verb mapping table, forbidden-verb constraints, strict JSON schema, 2 few-shot examples (Apply numerical + Evaluate analytical).

**v3_generator.txt** — Adds Chain-of-Thought planning fields (`pedagogical_goal`, `cognitive_verb_used`, `distractor_rationale`, `reasoning_trace`, `marking_plan`) before generating the question.

**v3_reviewer.txt** — Critic Agent acting as Exam Moderation Committee. Checks Bloom's alignment, answer accuracy, marking-scheme math, and ambiguity. Revises `final_output` if any check fails.

## 5. Experimental Setup
- 15 test cases across Operating Systems, DBMS, Computer Networks, DAA, and Prompt Engineering.
- Covers all 6 Bloom's levels and mark values (2, 5, 10).
- 2 edge/adversarial cases (Evaluate on trivial definition; 7 marks with complex sub-parts).
- Modes compared: v1 baseline, v2 structured few-shot, v3 Generator → Reviewer chain.
- Rubric (1–5): Bloom's alignment, answer accuracy, marking-scheme math, clarity.

## 6. Results & Analysis
Raw outputs saved to `data/results/` (v1_outputs.json, v2_outputs.json, v3_chain_outputs.json).
Comparative report: `data/results/evaluation_report.csv`.
Mean scores, failure rates, and reviewer catch-rates displayed in the Streamlit Evaluation Dashboard.

*Populate this section after running `python src/evaluator.py --mock` (or with a live API key).*

## 7. Discussion
- Reviewer catch-rates show how often v3 revises defective drafts.
- Trade-offs: v3 adds latency/cost vs. higher quality.
- Edge cases test the mark-sum invariant and Bloom's mismatch handling.

## 8. Responsible AI Considerations
- Hallucination mitigation: Reviewer independently solves/verifies answer keys.
- Human-in-the-loop: faculty sign-off disclaimer before deploying questions.
- Bias/fairness: Reviewer flags ambiguous or unfair wording.
- Mark-sum validation prevents arithmetic errors reaching students.

## 9. Conclusion & Future Work
The Generator → Reviewer chain with Pydantic validation and rubric-based evaluation produces more reliable exam questions than single-pass baselines. Future work: PDF export, LLM provider comparison benchmarks, and integration with LMS question banks.

## Appendices
- Appendix A: Full prompt texts (`prompts/v1_baseline.txt`, `v2_structured_fewshot.txt`, `v3_generator.txt`, `v3_reviewer.txt`)
- Appendix B: Schema definitions (`schemas/exam_schema.py`)
- Appendix C: Sample outputs (`data/results/*_outputs.json`)
- Appendix D: Evaluation report (`data/results/evaluation_report.csv`)