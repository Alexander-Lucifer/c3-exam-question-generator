"""Pipeline orchestrates v1 (single-pass) vs v3 (Generator -> Reviewer chain) modes."""

import json
import os
import sys
from typing import Any, Dict

# Ensure project root is on path so `schemas` and `src` resolve when run as a script.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from schemas.exam_schema import ExamPipelineOutput, GeneratedQuestion, ReviewerAudit
from src.llm_client import LLMClient, LLMClientFactory


_PROMPT_TOKENS = ("topic", "course", "subtopics", "bloom_level", "marks")


def _substitute(template: str, **kwargs) -> str:
    """Replace only {token} placeholders, leaving all other braces (e.g. JSON) intact."""
    for key in _PROMPT_TOKENS:
        if key in kwargs:
            template = template.replace("{" + key + "}", str(kwargs[key]))
    return template


def _load_prompt(name: str) -> str:
    base = os.path.join(os.path.dirname(os.path.dirname(__file__)), "prompts")
    path = os.path.join(base, name)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def run_v1_baseline(
    client: LLMClient,
    topic: str,
    bloom_level: str,
    marks: float,
    course: str = "",
    subtopics: str = "",
    temperature: float = 0.3,
) -> Dict[str, Any]:
    """Single-pass v1 baseline: one prompt produces the full question."""
    prompt = _substitute(
        _load_prompt("v1_baseline.txt"),
        topic=topic, bloom_level=bloom_level, marks=marks,
    )
    raw = client.generate_json(prompt, temperature=temperature)
    gq = GeneratedQuestion(**raw)
    # v1 has no reviewer; audit reflects pass-through
    audit = ReviewerAudit(
        bloom_alignment_pass=True,
        bloom_justification="v1 baseline: no reviewer check applied",
        ambiguity_issues=[],
        answer_accuracy_pass=True,
        marks_sum_valid=True,
        revision_applied=False,
    )
    return ExamPipelineOutput(
        initial_draft=gq, audit=audit, final_output=gq
    ).model_dump()


def run_v3_chain(
    client: LLMClient,
    topic: str,
    bloom_level: str,
    marks: float,
    course: str = "",
    subtopics: str = "",
    temperature: float = 0.3,
) -> Dict[str, Any]:
    """v3 chained workflow: Generator -> Reviewer -> (revision if needed)."""
    gen_prompt = _substitute(
        _load_prompt("v3_generator.txt"),
        topic=topic, course=course, subtopics=subtopics,
        bloom_level=bloom_level, marks=marks,
    )
    draft_raw = client.generate_json(gen_prompt, temperature=temperature)
    draft = GeneratedQuestion(**draft_raw)

    review_prompt = _substitute(
        _load_prompt("v3_reviewer.txt"),
        topic=topic, course=course, subtopics=subtopics,
        bloom_level=bloom_level, marks=marks,
        initial_draft=json.dumps(draft.model_dump(), indent=2),
    )
    review_raw = client.generate_json(review_prompt, temperature=0.0)
    audit = ReviewerAudit(
        bloom_alignment_pass=review_raw.get("bloom_alignment_pass", False),
        bloom_justification=review_raw.get("bloom_justification", ""),
        ambiguity_issues=review_raw.get("ambiguity_issues", []),
        answer_accuracy_pass=review_raw.get("answer_accuracy_pass", False),
        marks_sum_valid=review_raw.get("marks_sum_valid", False),
        revision_applied=review_raw.get("revision_applied", False),
    )

    final_raw = review_raw.get("final_output", draft_raw)
    final = GeneratedQuestion(**final_raw)

    return ExamPipelineOutput(
        initial_draft=draft, audit=audit, final_output=final
    ).model_dump()


def run_pipeline(
    mode: str,
    topic: str,
    bloom_level: str,
    marks: float,
    course: str = "",
    subtopics: str = "",
    use_mock: bool = False,
    temperature: float = 0.3,
) -> Dict[str, Any]:
    """Run the pipeline in the specified mode."""
    client = LLMClientFactory.create(use_mock=use_mock)
    if mode == "v1":
        return run_v1_baseline(
            client, topic, bloom_level, marks, course, subtopics, temperature
        )
    elif mode == "v3":
        return run_v3_chain(
            client, topic, bloom_level, marks, course, subtopics, temperature
        )
    else:
        raise ValueError(f"Unknown mode: {mode}. Use 'v1' or 'v3'.")


if __name__ == "__main__":
    import sys
    use_mock = "--mock" in sys.argv
    result = run_pipeline(
        mode="v3",
        topic="Banker's Algorithm",
        bloom_level="Apply",
        marks=10,
        course="Operating Systems",
        subtopics="Deadlock avoidance, resource allocation",
        use_mock=use_mock,
    )
    print(json.dumps(result, indent=2))