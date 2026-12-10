"""
schemas.py — Pydantic AI (Day 6) typed contracts.

WHY: An LLM/agent is unreliable if it returns free text. We force every
answer into a typed AnalystAnswer. In Pydantic-AI this is exactly the
`output_type`. Here the same model is the LangGraph state's output, the
Streamlit display model, and the eval checking model — one contract.

Models required by the brief: Query, DataLineage, AnalystAnswer.
Plus small helpers: QueryStep, AuditEntry.
"""
from __future__ import annotations
from datetime import datetime, timezone
from typing import Any, Literal, Optional
from pydantic import BaseModel, Field, model_validator


class Query(BaseModel):
    """One read-only query the agent wants to run. (No mutation is even representable.)"""
    query_id: str
    dataset_id: str
    object_type: str
    filters: dict[str, Any] = Field(default_factory=dict)
    reason: str = ""          # why this step is needed — shown to the analyst
    operation: Literal["read"] = "read"   # <-- guardrail: only 'read' can be constructed


class QueryPlan(BaseModel):
    """The full plan built BEFORE anything executes. Analyst can read it first."""
    question: str
    intent: str
    steps: list[Query]
    relevant_objects: list[str] = Field(default_factory=list)


class DataLineage(BaseModel):
    """Provenance for ONE executed step. Every AnalystAnswer must carry >=1 of these."""
    query_id: str
    dataset_id: str
    object_type: str
    filters: dict[str, Any] = Field(default_factory=dict)
    row_count: int = 0
    retrieved_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    source_owner: str = ""
    dataset_updated_at: str = ""

    def describe(self) -> str:
        f = ", ".join(f"{k}={v}" for k, v in self.filters.items()) or "no filter (all rows)"
        return f"[{self.query_id}] {self.dataset_id} ({self.object_type}) filter: {f} -> {self.row_count} rows @ {self.retrieved_at:%H:%M:%S}UTC"


class AnalystAnswer(BaseModel):
    """The ONLY shape a business user ever sees. (Pydantic-AI output_type equivalent.)"""
    question: str
    answer: str                                  # plain-English answer built from real rows
    result: list[dict[str, Any]] = Field(default_factory=list)   # structured rows behind the answer
    data_lineage: list[DataLineage] = Field(default_factory=list)
    caveats: list[str] = Field(default_factory=list)
    confidence: Literal["high", "medium", "low"]
    intent: str = ""
    refused: bool = False
    refusal_reason: str = ""
    review_status: Literal["pending", "approved", "rejected"] = "pending"

    @model_validator(mode="after")
    def lineage_is_mandatory(self):
        # Day-9 guardrail, enforced by the TYPE itself: no lineage -> no answer.
        if not self.data_lineage:
            raise ValueError("AnalystAnswer requires at least one DataLineage entry")
        return self


class AuditEntry(BaseModel):
    """One line of audit/audit_log.jsonl — written for allowed AND denied queries."""
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    user_role: str
    question: str
    intent: str = ""
    datasets_requested: list[str] = Field(default_factory=list)
    decision: Literal["allowed", "denied_access", "denied_mutation", "denied_no_lineage"]
    detail: str = ""
