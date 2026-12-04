# Milestone 1 Proposal — Exam Question Generator with Quality Check (Problem ID: C3)

## Title
Exam Question Generator with Automated Quality Assurance (Reviewer Chain)

## Problem & User Context
University faculty, teaching assistants, and exam coordinators spend significant time designing exam questions that align with Bloom's Taxonomy levels, include accurate answer keys, and have granular marking schemes that sum exactly to the allotted marks. LLMs can generate questions but often fail on: wrong Bloom's verb, vague marking schemes, arithmetic errors in mark totals, and shallow/inaccurate answers. This project addresses that gap with a Generator → Reviewer prompt chain plus rubric-based evaluation.

## Reason for Selection
Demonstrates core prompt engineering techniques — multi-step prompt chaining, few-shot prompting, constraint enforcement, Chain-of-Thought planning, and LLM-as-a-Judge evaluation — in a reusable, reproducible pipeline for a real academic use case.

## Stakeholders
- University faculty (exam setters)
- Teaching assistants (marking scheme users)
- Exam coordinators (quality assurance / moderation)
- Students (indirect beneficiaries of clearer, fairer questions)

## Task Definition
Input: syllabus topic, course context, Bloom's level, question type, max marks.
Output: strictly validated JSON containing the generated question, answer key, granular marking scheme (summing to max marks), and a Reviewer audit log (Bloom's alignment, ambiguity, answer accuracy, marks sum).

## Tech Approach
- Python pipeline + Streamlit UI
- Pydantic schemas with strict validation (mark-sum invariant)
- Multi-provider LLM client (OpenAI / Google / Anthropic) with retry, token logging, latency tracking, and a `--mock` offline mode
- Three prompt versions: v1 zero-shot baseline, v2 structured few-shot, v3 Generator → Reviewer chain
- Automated evaluator with 1–5 rubric scoring across 15 test cases

## Existing Solutions / Gap
Most exam-generator tools are single-prompt wrappers with no validation layer. This project's differentiator is the Reviewer critic agent that independently verifies and revises output, plus the automated rubric dashboard comparing prompt versions.

## Literature / References
- Bloom, B. S. (1956). *Taxonomy of Educational Objectives*.
- Anderson & Krathwohl (2001). *A Taxonomy for Learning, Teaching, and Assessing* (revised Bloom's).
- Prompt engineering: few-shot, Chain-of-Thought, LLM-as-a-Judge evaluation patterns.

## Initial Prompt Concept
v1 baseline: zero-shot instruction to generate question + answer key + marking scheme as JSON.
v2: adds role, Bloom's verb map, constraints, and 2 few-shot examples.
v3: Generator adds CoT planning fields; Reviewer audits and revises.