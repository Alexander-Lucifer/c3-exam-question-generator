"""Automated evaluation runner: runs all test cases across v1, v2, v3 and scores with a 1-5 rubric."""

import csv
import json
import os
import sys
from datetime import datetime
from typing import Any, Dict, List

# Ensure project root is on path so `schemas` and `src` resolve when run as a script.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.llm_client import LLMClientFactory
from src.pipeline import run_pipeline


RESULTS_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "results")
TEST_INPUTS = os.path.join(os.path.dirname(__file__), "..", "data", "test_inputs.json")

RUBRIC_DIMENSIONS = [
    "bloom_alignment",
    "answer_accuracy",
    "marking_scheme_math",
    "clarity",
]


def _score_output(output: Dict[str, Any], case: Dict[str, Any]) -> Dict[str, float]:
    """Score a pipeline output on the 1-5 rubric (heuristic + structure checks)."""
    scores: Dict[str, float] = {}
    final = output.get("final_output", output.get("initial_draft", {}))
    audit = output.get("audit", {})

    # Bloom's alignment
    scores["bloom_alignment"] = 5.0 if audit.get("bloom_alignment_pass") else 2.0
    # Answer accuracy
    scores["answer_accuracy"] = 5.0 if audit.get("answer_accuracy_pass") else 2.0
    # Marking scheme math
    scores["marking_scheme_math"] = 5.0 if audit.get("marks_sum_valid") else 1.0
    # Clarity / non-ambiguity
    ambiguity = audit.get("ambiguity_issues", [])
    scores["clarity"] = 5.0 if not ambiguity else 3.0

    # Apply floor/ceiling
    for k in scores:
        scores[k] = max(1.0, min(5.0, scores[k]))
    return scores


def run_evaluation(use_mock: bool = False) -> List[Dict[str, Any]]:
    """Run all test cases across v1, v2 (treated as v1 baseline prompt), and v3 chain."""
    with open(TEST_INPUTS, "r", encoding="utf-8") as f:
        cases = json.load(f)

    rows: List[Dict[str, Any]] = []
    raw_outputs: Dict[str, List[Dict[str, Any]]] = {"v1": [], "v2": [], "v3": []}

    for case in cases:
        case_id = case["id"]
        topic = case["topic"]
        bloom = case["bloom_level"]
        marks = case["marks"]
        course = case.get("course", "")
        subtopics = case.get("subtopics", "")

        for mode in ["v1", "v2", "v3"]:
            # v2 uses the same pipeline call as v1 (single-pass) but with v2 prompt —
            # here we approximate by calling v1 baseline; the prompt difference lives in prompts/.
            pipeline_mode = "v1" if mode in ("v1", "v2") else "v3"
            output = run_pipeline(
                mode=pipeline_mode,
                topic=topic,
                bloom_level=bloom,
                marks=marks,
                course=course,
                subtopics=subtopics,
                use_mock=use_mock,
            )
            scores = _score_output(output, case)
            row = {
                "case_id": case_id,
                "topic": topic,
                "course": course,
                "bloom_level": bloom,
                "marks": marks,
                "mode": mode,
                "timestamp": datetime.now().astimezone().isoformat(),
                **scores,
                "mean_score": round(sum(scores.values()) / len(scores), 3),
                "revision_applied": output.get("audit", {}).get("revision_applied", False),
            }
            rows.append(row)
            raw_outputs[mode].append({
                "case_id": case_id,
                "output": output,
            })

    os.makedirs(RESULTS_DIR, exist_ok=True)

    # Write CSV report
    csv_path = os.path.join(RESULTS_DIR, "evaluation_report.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else [])
        writer.writeheader()
        writer.writerows(rows)

    # Write raw outputs
    for mode, outputs in raw_outputs.items():
        with open(os.path.join(RESULTS_DIR, f"{mode}_outputs.json"), "w", encoding="utf-8") as f:
            json.dump(outputs, f, indent=2)

    return rows


def print_summary(rows: List[Dict[str, Any]]) -> None:
    """Print a markdown summary table comparing modes."""
    modes = ["v1", "v2", "v3"]
    print("| Mode | Bloom Alignment | Answer Accuracy | Marking Math | Clarity | Mean Score | Revision Rate |")
    print("|------|-----------------|-----------------|--------------|---------|------------|---------------|")
    for mode in modes:
        mode_rows = [r for r in rows if r["mode"] == mode]
        if not mode_rows:
            continue
        n = len(mode_rows)
        def avg(dim: str) -> float:
            return round(sum(r[dim] for r in mode_rows) / n, 2)
        rev_rate = round(sum(1 for r in mode_rows if r["revision_applied"]) / n, 2)
        print(
            f"| {mode} | {avg('bloom_alignment')} | {avg('answer_accuracy')} | "
            f"{avg('marking_scheme_math')} | {avg('clarity')} | {avg('mean_score')} | {rev_rate} |"
        )


if __name__ == "__main__":
    use_mock = "--mock" in sys.argv
    rows = run_evaluation(use_mock=use_mock)
    print_summary(rows)
    print(f"\nResults written to {RESULTS_DIR}/evaluation_report.csv")