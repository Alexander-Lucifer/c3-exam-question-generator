"""Pydantic models enforcing strict JSON structure & mark sums for the exam question generator."""

from typing import List
from pydantic import BaseModel, Field, model_validator


class MarkingStep(BaseModel):
    """A single granular step in the marking scheme."""

    step_number: int = Field(ge=1, description="Sequential step number starting at 1")
    criterion: str = Field(min_length=1, description="What is being marked")
    marks: float = Field(ge=0, description="Marks allocated to this step")


class GeneratedQuestion(BaseModel):
    """A validated generated exam question with answer key and marking scheme."""

    question_text: str = Field(min_length=1, description="The exam question text")
    bloom_level_target: str = Field(min_length=1, description="Target Bloom's level")
    cognitive_verb_used: str = Field(min_length=1, description="Bloom's action verb used")
    answer_key: str = Field(min_length=1, description="Comprehensive answer key")
    marking_scheme: List[MarkingStep] = Field(
        min_length=1, description="Granular step-by-step marking scheme"
    )
    total_marks: float = Field(ge=0, description="Total marks for the question")

    @model_validator(mode="after")
    def _validate_mark_sum(self) -> "GeneratedQuestion":
        """Verify marking scheme sums exactly to total_marks."""
        scheme_sum = sum(step.marks for step in self.marking_scheme)
        if abs(scheme_sum - self.total_marks) > 1e-6:
            raise ValueError(
                f"marking scheme sum ({scheme_sum}) != total_marks ({self.total_marks})"
            )
        return self


class ReviewerAudit(BaseModel):
    """Audit result from the Reviewer/Critic agent."""

    bloom_alignment_pass: bool = Field(description="Bloom's level alignment check passed")
    bloom_justification: str = Field(min_length=1, description="Justification for Bloom's check")
    ambiguity_issues: List[str] = Field(description="List of ambiguity issues found")
    answer_accuracy_pass: bool = Field(description="Answer accuracy check passed")
    marks_sum_valid: bool = Field(description="Marks sum check passed")
    revision_applied: bool = Field(description="Whether a revision was applied")


class ExamPipelineOutput(BaseModel):
    """Full pipeline output: initial draft, audit, and final approved question."""

    initial_draft: GeneratedQuestion
    audit: ReviewerAudit
    final_output: GeneratedQuestion

    @model_validator(mode="after")
    def _validate_mark_sum(self) -> "ExamPipelineOutput":
        """Verify marking scheme sums exactly to total_marks for both drafts."""

        for label, gq in [("initial_draft", self.initial_draft), ("final_output", self.final_output)]:
            scheme_sum = sum(step.marks for step in gq.marking_scheme)
            if abs(scheme_sum - gq.total_marks) > 1e-6:
                raise ValueError(
                    f"{label}: marking scheme sum ({scheme_sum}) != total_marks ({gq.total_marks})"
                )
        return self