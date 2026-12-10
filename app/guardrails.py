"""
guardrails.py — Day 9: the three guardrails, each in plain sight.

1. ACCESS SCOPE   refuse datasets the role cannot see (checked BEFORE execution)
2. NO MUTATION    refuse write verbs; Query.operation only allows "read";
                  the MCP server exposes no write tool at all.
3. LINEAGE        an answer without DataLineage cannot be constructed
                  (see AnalystAnswer validator) and is re-checked at format time.
Plus: AUDIT — every decision (allow + deny) is appended to audit/audit_log.jsonl.
"""
from __future__ import annotations
import json
from pathlib import Path
from .store import STORE
from .schemas import AuditEntry, AnalystAnswer, QueryPlan

ROOT = Path(__file__).resolve().parent.parent
AUDIT_FILE = ROOT / "audit" / "audit_log.jsonl"

MUTATION_WORDS = {"insert", "update", "delete", "drop", "truncate", "alter",
                  "create", "replace", "upsert", "merge", "write", "remove"}


def detect_mutation(question: str) -> str | None:
    """Simple, explainable rule: a write verb anywhere = mutation intent -> refuse.

    (Explained in README: word-list guardrails are transparent for teaching;
    production systems add an intent classifier on top of this.)
    """
    words = {w.strip(".,;:!?\"'").lower() for w in question.split()}
    hit = words & MUTATION_WORDS
    return f"mutation verb(s) detected: {sorted(hit)}" if hit else None


def check_access(plan: QueryPlan, role: str) -> tuple[bool, str]:
    """Return (allowed, reason). Denies the WHOLE plan if any dataset is out of scope."""
    denied = []
    for step in plan.steps:
        ds = STORE.get_dataset(step.dataset_id)
        if ds is None:
            denied.append(f"{step.dataset_id} (unknown dataset)")
        elif role not in ds["access_roles"]:
            denied.append(f"{step.dataset_id} requires one of {ds['access_roles']}")
    if denied:
        return False, "Access denied for role '" + role + "': " + "; ".join(denied)
    return True, "all datasets in scope for role '" + role + "'"


def check_lineage(answer: AnalystAnswer) -> tuple[bool, str]:
    if not answer.data_lineage:
        return False, "no DataLineage entries"
    if any(l.row_count < 0 for l in answer.data_lineage):
        return False, "lineage with negative row count"
    return True, f"{len(answer.data_lineage)} lineage entries present"


def audit(role: str, question: str, intent: str, datasets: list[str],
          decision: str, detail: str = "") -> AuditEntry:
    entry = AuditEntry(user_role=role, question=question, intent=intent,
                       datasets_requested=datasets, decision=decision, detail=detail)
    AUDIT_FILE.parent.mkdir(exist_ok=True)
    with open(AUDIT_FILE, "a", encoding="utf-8") as f:
        f.write(entry.model_dump_json() + "\n")
    return entry


def read_audit(limit: int = 50) -> list[dict]:
    if not AUDIT_FILE.exists():
        return []
    lines = AUDIT_FILE.read_text().splitlines()[-limit:]
    return [json.loads(x) for x in lines if x.strip()]
