"""Eval runner — Day 9/10 style: score the agent against ground truth.

Run: python scripts/run_eval.py   (also writes evals/eval_results.json)
Pass = refusal matches AND every answer_contains substring present
       AND every expected dataset appears in the answer's lineage.
"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.graph import run_question

ROOT = Path(__file__).resolve().parent.parent


def main():
    items = json.loads((ROOT / "evals" / "eval_questions.json").read_text())
    results, passed = [], 0
    print(f"{'Q':<4}{'PASS':<6}INTENT / REFUSED / DETAIL")
    for it in items:
        ans, _ = run_question(it["question"], user_role=it.get("role", "analyst"), auto_approve=True)
        problems = []
        if ans.refused != it.get("expect_refused", False):
            problems.append(f"refused={ans.refused} expected {it.get('expect_refused')}")
        for s in it.get("answer_contains", []):
            if s.lower() not in ans.answer.lower():
                problems.append(f"missing '{s}' in answer")
        lineage_ds = {l.dataset_id for l in ans.data_lineage}
        for d in it.get("expected_datasets", []):
            if d not in lineage_ds:
                problems.append(f"dataset {d} not in lineage {sorted(lineage_ds)}")
        ok = not problems
        passed += ok
        print(f"Q{it['id']:<3}{'PASS' if ok else 'FAIL':<6}{ans.intent} refused={ans.refused} conf={ans.confidence} " + ("; ".join(problems)))
        results.append({**it, "pass": ok, "intent": ans.intent, "refused": ans.refused,
                        "confidence": ans.confidence, "problems": problems,
                        "answer": ans.answer, "lineage_datasets": sorted(lineage_ds)})
    print(f"\nSCORE: {passed}/{len(items)} passed")
    (ROOT / "evals" / "eval_results.json").write_text(json.dumps(results, indent=2))
    print("Wrote evals/eval_results.json")
    return 0 if passed == len(items) else 1


if __name__ == "__main__":
    raise SystemExit(main())
