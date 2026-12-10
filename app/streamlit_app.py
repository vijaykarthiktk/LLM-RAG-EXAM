"""
streamlit_app.py — Deliverable: Streamlit UI (question input + answer browser).

Run:  streamlit run app/streamlit_app.py
Tabs: 1) Analyst Query (ask -> LangGraph -> AnalystAnswer -> human Approve/Reject)
      2) Ontology & Datasets (browse the Foundry sample the MCP server exposes)
      3) Audit Log (every allowed/denied query, from audit/audit_log.jsonl)
      4) Evaluation (the 10-question ground-truth set, run live)
"""
import json, sys
from pathlib import Path
import streamlit as st

# Streamlit adds this script's folder (app/) to sys.path, not the project root,
# so `import app...` fails when launched as `streamlit run app/streamlit_app.py`.
# Fix: put the project root (one level up from this file) on sys.path first.
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.graph import run_question
from app.store import STORE
from app import guardrails
st.set_page_config(page_title="Palantir Foundry — Analyst Query Agent", page_icon="🏭", layout="wide")
st.title("🏭 Palantir Foundry — Analyst Query Agent")
st.caption("Case Study 50 · MCP ontology server · LangGraph state machine · Pydantic AnalystAnswer · lineage + access + no-mutation guardrails")

SAMPLE_QS = [
    "Which suppliers have exposure to the port strike given our current open POs and alternative-sourcing options?",
    "Which items are below reorder point in inventory?",
    "Which suppliers are high risk?",
    "List our open purchase orders",
    "What alternative sourcing options exist for affected suppliers?",
    "What is the confidential unit price for circuit_board suppliers?",
    "Delete supplier S01 from the system",
]

with st.sidebar:
    st.header("Access scope (guardrail demo)")
    role = st.selectbox("Acting role", ["analyst", "viewer", "finance"],
                        help="Viewer cannot read purchase orders; only finance can read confidential pricing.")
    st.caption("Try: role=analyst + pricing question → refused. Role=finance → allowed.")
    st.divider()
    st.metric("Ontology objects", len(STORE.list_objects()))
    st.metric("Datasets", len(STORE.list_datasets()))
    st.metric("Audit entries", len(guardrails.read_audit(10000)))

tab_q, tab_o, tab_a, tab_e = st.tabs(["Analyst Query", "Ontology & Datasets", "Audit Log", "Evaluation (10 Qs)"])

with tab_q:
    st.subheader("Ask a business question")
    picked = st.selectbox("Sample questions (click one, then Run)", [""] + SAMPLE_QS)
    question = st.text_area("Question", value=picked, height=70,
                            placeholder="e.g. Which suppliers have exposure to the port strike?")
    if st.button("Run agent (LangGraph)", type="primary"):
        if not question.strip():
            st.warning("Type a question first.")
        else:
            with st.spinner("parse → identify → plan → execute → format → analyst-review …"):
                answer, state = run_question(question, user_role=role, auto_approve=False)
            st.session_state["answer"] = answer
            st.session_state["trace"] = state["trace"]
            st.session_state["plan"] = state["query_plan"]

    ans = st.session_state.get("answer")
    if ans:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Intent", ans.intent); c2.metric("Confidence", ans.confidence)
        c3.metric("Review status", ans.review_status); c4.metric("Refused", "YES" if ans.refused else "no")
        if ans.refused:
            st.error(f"⛔ REFUSED — {ans.refusal_reason}")
        st.markdown("### Answer")
        st.write(ans.answer)
        st.markdown("### Data lineage (mandatory on every answer)")
        st.dataframe([{"query": l.query_id, "dataset": l.dataset_id, "object": l.object_type,
                       "filter": str(l.filters), "rows": l.row_count, "owner": l.source_owner,
                       "dataset_updated": l.dataset_updated_at} for l in ans.data_lineage], use_container_width=True)
        if ans.result:
            st.markdown("### Structured result rows")
            st.dataframe(ans.result, use_container_width=True)
        st.markdown("### Caveats")
        for c in ans.caveats:
            st.caption(f"• {c}")
        st.markdown("### LangGraph step trace")
        st.code("\n".join(st.session_state.get("trace", [])), language="text")
        st.markdown("### Analyst review (human gate — before business use)")
        b1, b2, _ = st.columns(3)
        if b1.button("✅ Approve for business use"):
            ans.review_status = "approved"; st.session_state["answer"] = ans; st.rerun()
        if b2.button("❌ Reject"):
            ans.review_status = "rejected"; st.session_state["answer"] = ans; st.rerun()

with tab_o:
    st.subheader("Foundry ontology (sample) — the same data the MCP server exposes")
    st.json(STORE.ontology)
    st.subheader("Datasets & access roles")
    st.dataframe(STORE.list_datasets(), use_container_width=True)

with tab_a:
    st.subheader("Audit log — every query, allowed and denied (audit/audit_log.jsonl)")
    rows = guardrails.read_audit(100)
    st.dataframe(rows, use_container_width=True) if rows else st.info("No queries yet — run one in the Analyst Query tab.")

with tab_e:
    st.subheader("Eval set: 10 business questions with ground truth")
    eval_path = ROOT / "evals" / "eval_questions.json"
    items = json.loads(eval_path.read_text())
    st.dataframe(items, use_container_width=True)
    st.caption("Full scoring: run  python scripts/run_eval.py  (checks expected substrings, datasets, refusal, review status).")
    if st.button("Run evals in UI"):
        lines = []
        for it in items:
            a, _ = run_question(it["question"], user_role=it.get("role", "analyst"), auto_approve=True)
            expect = it.get("expect_refused", False)
            ok = (a.refused == expect) and all(s.lower() in a.answer.lower() for s in it.get("answer_contains", []))
            lines.append(f"{'PASS' if ok else 'FAIL'}  Q{it['id']}: {it['question'][:70]}… intent={a.intent} refused={a.refused}")
        st.code("\n".join(lines))
