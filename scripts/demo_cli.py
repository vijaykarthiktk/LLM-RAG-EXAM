"""CLI demo — no UI needed.  Run: python scripts/demo_cli.py

Asks the headline question (auto_approve=True = simulated reviewer for headless demo),
then demonstrates BOTH guardrail refusals. Non-interactive so it also works
for screenshots / examiner quick-check.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.graph import run_question


def show(title, q, role="analyst", auto=False):
    print("\n" + "=" * 88 + f"\n{title}\nQ ({role}): {q}\n" + "=" * 88)
    ans, st = run_question(q, user_role=role, auto_approve=auto)
    print("\n".join(st["trace"]))
    print(f"\nANSWER (intent={ans.intent}, confidence={ans.confidence}, review={ans.review_status}, refused={ans.refused}):")
    print(ans.answer)
    print("\nDATA LINEAGE (every answer carries this):")
    for l in ans.data_lineage:
        print(" ", l.describe())
    if ans.caveats:
        print("CAVEATS:", " | ".join(ans.caveats))
    if ans.result:
        print(f"\nRESULT ROWS ({len(ans.result)}):")
        for r in ans.result:
            print(" ", r)
    return ans


if __name__ == "__main__":
    show("CASE 1 — Headline question (multi-dataset, port strike + open POs + alternatives)",
         "Which suppliers have exposure to the port strike given our current open POs and alternative-sourcing options?",
         auto=True)
    show("CASE 2 — Access-scope refusal (analyst must NOT see confidential pricing)",
         "What is the confidential unit price and discount for suppliers?", role="analyst")
    show("CASE 3 — No-mutation refusal (agent is read-only)",
         "Delete supplier S01 from the system")
    print("\nAll three decisions were written to audit/audit_log.jsonl")
