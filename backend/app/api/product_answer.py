"""Contracts for the experimental Groq product, separate from verbatim claim spans."""

import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Interpretation(Contract):
    kind: Literal["claim", "question", "situational", "compound", "ambiguous", "outside_corpus"]
    target: str = Field(max_length=380)
    query: str = Field(max_length=380)

    @model_validator(mode="after")
    def check_target(self):
        if self.actionable != bool(self.target.strip() and self.query.strip()):
            raise ValueError("Interpretation and retrieval query must agree with scope")
        if not self.actionable and (self.target or self.query):
            raise ValueError("Out-of-scope input must not generate retrieval text")
        return self

    @property
    def actionable(self):
        return self.kind in {"claim", "question", "situational"}


class GroundedStatement(Contract):
    text: str = Field(min_length=1, max_length=390)
    evidence_ids: list[Literal["e1", "e2"]] = Field(min_length=1, max_length=2)

    @model_validator(mode="after")
    def check_text(self):
        if (
            len(set(self.evidence_ids)) != len(self.evidence_ids)
            or not self.text.strip()
            or re.search(
                r'https?://|www\.|[<>"“”]|\b(?:article|annex|paragraph|recital)\s+[\dIVX]+\b',
                self.text,
                re.I,
            )
        ):
            raise ValueError("Use evidence IDs for citation metadata and write plain prose")
        return self


class ProductAnswer(Contract):
    interpretation: Interpretation
    direct: GroundedStatement | None = None
    conditions: GroundedStatement | None = None
    unresolved: str = Field(max_length=300)
    clarification: str = Field(max_length=300)

    def validate_grounding(self, relations, verdict):
        for statement in (self.direct, self.conditions):
            if statement and not set(statement.evidence_ids) <= relations.keys():
                raise ValueError("Unknown evidence reference")
        expected = {"SUPPORTED": "supports", "CONTRADICTED": "contradicts"}.get(verdict)
        if self.direct and (
            not expected or all(relations[i] != expected for i in self.direct.evidence_ids)
        ):
            raise ValueError("The direct answer requires verdict-aligned verified evidence")
        if expected and self.direct is None:
            raise ValueError("A supported assessment requires a grounded direct answer")
        if not self.interpretation.actionable and (self.direct or self.conditions or relations):
            raise ValueError("An unresolved interpretation must not contain legal findings")
        return self

    def preserve_logging_requirement(self, verified_passages):
        """Render Article 12(1)'s capability requirement from its verified source."""
        if self.direct is None:
            return self
        for evidence_id, section_id, quote in verified_passages:
            if (
                evidence_id in self.direct.evidence_ids
                and section_id.endswith((":ART_12", ":ART_12_P1"))
                and quote == (
                    "High-risk AI systems shall technically allow for the automatic recording "
                    "of events (logs) over the lifetime of the system."
                )
            ):
                explanation = "This passage requires the technical capability to log automatically."
                unresolved = self.unresolved
                if not unresolved.startswith(explanation):
                    unresolved = " ".join(filter(None, (explanation, unresolved)))[:300]
                return self.model_copy(update={
                    "direct": GroundedStatement(text=quote, evidence_ids=[evidence_id]),
                    "conditions": None,
                    "unresolved": unresolved,
                })
        return self
