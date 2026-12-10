"""Smoke tests — plain asserts, no pytest needed. Run: python tests/smoke_test.py"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.graph import run_question
from app.schemas import AnalystAnswer

# 1 headline multi-dataset answer with lineage
a, _ = run_question("Which suppliers have exposure to the port strike given our open POs and alternative-sourcing options?", auto_approve=True)
assert not a.refused and "Pacific Components" in a.answer and "PO-1001" in a.answer
assert len(a.data_lineage) >= 5 and a.confidence == "high" and a.review_status == "approved"
print("PASS 1 headline exposure answer + lineage + confidence")

# 2 access-scope refusal, and lineage STILL attached to the refusal
a, _ = run_question("What is the confidential unit price?", user_role="analyst")
assert a.refused and "Access denied" in a.answer and len(a.data_lineage) >= 1
print("PASS 2 access-scope refusal (analyst vs finance-only pricing)")

# 3 same question succeeds for finance
a, _ = run_question("What is the confidential unit price?", user_role="finance", auto_approve=True)
assert not a.refused and "circuit_board" in a.answer
print("PASS 3 finance role CAN read pricing")

# 4 no-mutation refusal
a, _ = run_question("Delete supplier S01")
assert a.refused and "mutation" in a.answer.lower()
print("PASS 4 no-mutation refusal")

# 5 AnalystAnswer type itself refuses to exist without lineage
try:
    AnalystAnswer(question="x", answer="y", confidence="high")
    raise AssertionError("lineage-less answer should not validate")
except Exception:
    print("PASS 5 Pydantic validator blocks lineage-less answers")

# 6 default (non-auto) flow stays pending at the human gate
a, _ = run_question("Which suppliers are high risk?")
assert a.review_status == "pending"
print("PASS 6 analyst-review gate defaults to pending")
print("\nALL SMOKE TESTS PASSED")
