"""
graph.py — Day 8: LangGraph state machine (the heart of the agent).

    parse-question -> identify-relevant-ontologies -> construct-query-plan
      -> execute-queries -> format-answer-with-lineage -> analyst-review (HUMAN GATE)

EXPLAIN IT THIS WAY (exam answer):
  State      = one AnalystState dict carried between nodes (question, plan, rows, lineage...).
  Nodes      = 6 small, separately testable functions (one per step above).
  Edges      = fixed sequence; the only "branching" is refusal, which still flows
               to format-answer so even refusals are typed AnalystAnswers.
  Human gate = analyst-review. Nothing is 'approved' for business use until a
               human sets review_status=approved (Streamlit button / CLI prompt).
               Headless evals pass auto_approve=True and are labelled as a
               simulated reviewer — never silently treated as real approval.

THE "BRAIN": parse/identify/plan use transparent keyword rules (not an LLM call),
so the demo runs offline with no API key and every decision is traceable in
state['trace']. To use a real LLM in production, replace parse_question() with
a Pydantic-AI structured call returning Intent — the rest of the graph is unchanged.
"""
from __future__ import annotations
from datetime import datetime, timezone
from typing import TypedDict

from langgraph.graph import StateGraph, START, END

from .store import STORE
from .schemas import AnalystAnswer, DataLineage, Query, QueryPlan
from . import guardrails
from .tools import ontology_traversal_tool  # Day 5 LangChain tool, used in identify step


class AnalystState(TypedDict, total=False):
    question: str
    user_role: str
    auto_approve: bool
    intent: str
    flags: dict
    relevant_objects: list[str]
    query_plan: QueryPlan
    executed: dict            # dataset_id -> rows
    lineage: list[DataLineage]
    answer: AnalystAnswer
    refused: bool
    refusal_reason: str
    review_decision: str
    trace: list[str]
    caveats: list[str]


# ---------------------------------------------------------------- parse
def _flags(q: str) -> dict:
    ql = q.lower()
    return {
        "mutation": guardrails.detect_mutation(q) is not None,
        "restricted": any(w in ql for w in ["pricing", "unit price", "confidential", "discount", "cost per unit"]),
        "strike": any(w in ql for w in ["strike", "blocked", "port", "exposure", "affected"]),
        "alt": any(w in ql for w in ["alternative", "alt sourcing", "backup", "switch", "second supplier"]),
        "inventory": any(w in ql for w in ["inventory", "low stock", "shortage", "reorder", "stock"]),
        "risk": "risk" in ql,
        "open_po": any(w in ql for w in ["purchase order", "open po", "due before", "due in", "po "]) or "open pos" in ql,
    }


def node_parse(state: AnalystState) -> AnalystState:
    f = _flags(state["question"])
    state["flags"] = f
    state["trace"] = state.get("trace", []) + [f"parse-question: flags={ {k: v for k, v in f.items() if v} }"]
    if f["mutation"]:
        state.update(intent="mutation_refused", refused=True,
                     refusal_reason=f"Refused: mutation request ({guardrails.detect_mutation(state['question'])}). This agent is read-only.")
    elif f["restricted"]:
        state.update(intent="restricted_pricing")
    elif f["strike"]:
        state.update(intent="port_strike_exposure")
    elif f["alt"]:
        state.update(intent="alternative_sourcing")
    elif f["inventory"]:
        state.update(intent="low_inventory")
    elif f["risk"]:
        state.update(intent="supplier_risk")
    elif f["open_po"]:
        state.update(intent="open_purchase_orders")
    else:
        state.update(intent="supplier_overview")
    state["trace"].append(f"  intent = {state['intent']}")
    return state


# ---------------------------------------------------------------- identify
OBJECT_KEYWORDS = {
    "Supplier": ["supplier", "vendor"], "PurchaseOrder": ["purchase order", "po-", "po ", "order"],
    "Shipment": ["shipment", "shipped", "in transit"], "Port": ["port", "strike"],
    "Inventory": ["inventory", "stock"], "AlternativeSourcing": ["alternative", "backup"],
    "SupplierPricingConfidential": ["pricing", "price", "discount"],
}


def node_identify(state: AnalystState) -> AnalystState:
    ql = state["question"].lower()
    objs = [o for o, kws in OBJECT_KEYWORDS.items() if any(k in ql for k in kws)]
    # strike reasoning always needs the full chain Supplier->PO->Shipment->Port
    if state["intent"] == "port_strike_exposure" and not objs:
        objs = ["Supplier", "PurchaseOrder", "Shipment", "Port"]
    if state["intent"] == "supplier_overview" and not objs:
        objs = ["Supplier"]
    state["relevant_objects"] = objs
    for o in objs:  # Day-5 tool call, recorded in trace so the UI can show it
        state["trace"].append(f"identify: {ontology_traversal_tool.invoke(o)}")
    return state


# ---------------------------------------------------------------- plan
def node_plan(state: AnalystState) -> AnalystState:
    f, steps, n = state["flags"], [], [0]

    def add(ds, obj, filters, reason):
        if any(s.dataset_id == ds for s in steps):
            return
        n[0] += 1
        steps.append(Query(query_id=f"Q{n[0]}", dataset_id=ds, object_type=obj, filters=filters, reason=reason))

    if f["mutation"]:
        steps = []
    elif f["restricted"]:
        add("ds_supplier_pricing", "SupplierPricingConfidential", {}, "question asks for negotiated pricing")
        add("ds_suppliers", "Supplier", {}, "identify which supplier pricing refers to")
    elif f["strike"] or f["alt"]:
        add("ds_ports", "Port", {"strike_flag": "strike"}, "find strike-affected ports")
        add("ds_shipments", "Shipment", {"status": "blocked_at_port"}, "shipments actually blocked at port")
        add("ds_purchase_orders", "PurchaseOrder", {"status": "open"}, "only open POs create exposure")
        add("ds_suppliers", "Supplier", {}, "map POs/ports back to supplier names & primary port")
        if f["alt"] or f["strike"]:
            add("ds_alt_sourcing", "AlternativeSourcing", {}, "backup suppliers for affected items")
        add("ds_inventory", "Inventory", {}, "is there buffer stock while blocked?")
    elif f["inventory"]:
        add("ds_inventory", "Inventory", {}, "find items below reorder point")
        add("ds_purchase_orders", "PurchaseOrder", {"status": "open"}, "what replenishment is already on order?")
    elif f["risk"]:
        add("ds_suppliers", "Supplier", {}, "risk_tier per supplier")
        add("ds_purchase_orders", "PurchaseOrder", {"status": "open"}, "open exposure per risky supplier")
    elif f["open_po"]:
        add("ds_purchase_orders", "PurchaseOrder", {"status": "open"}, "open purchase orders")
        add("ds_shipments", "Shipment", {}, "shipment status per PO")
        add("ds_suppliers", "Supplier", {}, "supplier names")
    else:
        add("ds_suppliers", "Supplier", {}, "supplier overview")
        add("ds_purchase_orders", "PurchaseOrder", {"status": "open"}, "current open exposure")

    state["query_plan"] = QueryPlan(question=state["question"], intent=state["intent"],
                                    steps=steps, relevant_objects=state["relevant_objects"])
    state["trace"].append("construct-plan: " + "; ".join(
        f"{s.query_id} {s.dataset_id} {s.filters or 'all'} ({s.reason})" for s in steps) or "construct-plan: (refused, no steps)")
    return state


# ---------------------------------------------------------------- execute
def node_execute(state: AnalystState) -> AnalystState:
    plan, role = state["query_plan"], state.get("user_role", "analyst")
    state["executed"], state["lineage"] = {}, []

    if state.get("refused"):  # mutation
        guardrails.audit(role, state["question"], state["intent"], [], "denied_mutation", state["refusal_reason"])
        state["lineage"] = [DataLineage(query_id="Q0", dataset_id="no_dataset_mutation_refused",
                                        object_type="None", filters={}, row_count=0)]
        state["trace"].append("execute: REFUSED (mutation) — no dataset touched")
        return state

    ok, why = guardrails.check_access(plan, role)   # guardrail BEFORE execution
    if not ok:
        guardrails.audit(role, state["question"], state["intent"],
                         [s.dataset_id for s in plan.steps], "denied_access", why)
        state.update(refused=True, refusal_reason=why)
        state["lineage"] = [DataLineage(query_id=plan.steps[0].query_id, dataset_id=plan.steps[0].dataset_id,
                                        object_type=plan.steps[0].object_type, filters=plan.steps[0].filters,
                                        row_count=0, source_owner=STORE.get_dataset(plan.steps[0].dataset_id)["owner"])]
        state["trace"].append(f"execute: REFUSED {why}")
        return state

    for s in plan.steps:
        rows = STORE.query(s.dataset_id, s.filters, limit=100)
        state["executed"][s.dataset_id] = rows
        ds = STORE.get_dataset(s.dataset_id)
        state["lineage"].append(DataLineage(
            query_id=s.query_id, dataset_id=s.dataset_id, object_type=s.object_type,
            filters=s.filters, row_count=len(rows),
            retrieved_at=datetime.now(timezone.utc), source_owner=ds["owner"],
            dataset_updated_at=ds["updated_at"]))
        state["trace"].append(f"execute: {s.query_id} {s.dataset_id} -> {len(rows)} rows")
    guardrails.audit(role, state["question"], state["intent"],
                     [s.dataset_id for s in plan.steps], "allowed", f"{len(plan.steps)} read queries")
    return state


# ---------------------------------------------------------------- format
def _compose(state: AnalystState) -> tuple[str, list[dict], list[str], str]:
    """Join rows across datasets (ontology traversal) and write the answer from REAL rows."""
    ex, caveats = state["executed"], ["Snapshot data — check dataset updated_at in lineage before acting."]
    suppliers = {r["supplier_id"]: r for r in ex.get("ds_suppliers", STORE.query("ds_suppliers"))}
    if state.get("refused"):
        extra = ["Mutation attempts are refused unconditionally."] if state["intent"] == "mutation_refused" else []
        return (state["refusal_reason"] + " Ask a user with the required role, or rephrase to in-scope data.",
                [], caveats + ["No data was returned. This refusal is itself audit-logged."] + extra, "low")

    pos = ex.get("ds_purchase_orders", [])
    parts, result = [], []
    low_items = {r["item"]: r for r in ex.get("ds_inventory", []) if r["on_hand"] < r["reorder_point"]}

    if state["intent"] == "port_strike_exposure":
        ports = ex.get("ds_ports", [])
        blocked = {r["po_id"] for r in ex.get("ds_shipments", [])}
        strike_ports = {p["port_id"] for p in ports}
        affected = [po for po in pos if po["po_id"] in blocked
                    or suppliers.get(po["supplier_id"], {}).get("primary_port") in strike_ports]
        result = [dict(po, supplier=suppliers.get(po["supplier_id"], {}).get("name"),
                       exposure_reason="blocked_at_port" if po["po_id"] in blocked else "primary_port_on_strike")
                  for po in affected]
        names = ", ".join(sorted({r["supplier"] for r in result}))
        parts.append(f"{len(ports)} port(s) on strike ({', '.join(p['port_name'] for p in ports)}). "
                     f"{len(result)} open PO(s) exposed, from supplier(s): {names}. "
                     + " ".join(f"{r['po_id']} ({r['supplier']}, {r['item']} x{r['quantity']}, due {r['due_date']})" for r in result))
        alts = [a for a in ex.get("ds_alt_sourcing", [])
                if a["supplier_id"] in {r["supplier_id"] for r in result}]
        if alts:
            parts.append("Alternative sourcing: " + "; ".join(
                f"{suppliers[a['supplier_id']]['name']} can source {a['item']} from "
                f"{suppliers.get(a['alternative_supplier_id'], {}).get('name', a['alternative_supplier_id'])} "
                f"(lead {a['lead_time_days']}d, capacity {a['capacity_units']})" for a in alts))
            for a in alts:  # capacity caveat — the kind of nuance an analyst must catch
                need = sum(r["quantity"] for r in result if r["supplier_id"] == a["supplier_id"] and r["item"] == a["item"])
                if a["capacity_units"] < need:
                    caveats.append(f"Alt capacity for {a['item']} ({a['capacity_units']}) < exposed quantity ({need}).")
        if low_items:
            parts.append("Buffer stock is LOW for: " + ", ".join(
                f"{i} (on hand {r['on_hand']} < reorder {r['reorder_point']})" for i, r in low_items.items()
                if i in {r['item'] for r in result}))
        conf = "high" if len(ex) >= 4 else "medium"
    elif state["intent"] == "alternative_sourcing":
        result = ex.get("ds_alt_sourcing", [])
        parts.append("Qualified alternatives: " + "; ".join(
            f"{suppliers.get(a['supplier_id'], {}).get('name', a['supplier_id'])} -> "
            f"{suppliers.get(a['alternative_supplier_id'], {}).get('name', a['alternative_supplier_id'])} "
            f"for {a['item']} (lead {a['lead_time_days']}d, capacity {a['capacity_units']})" for a in result))
        conf = "high" if result else "low"
    elif state["intent"] == "low_inventory":
        result = [r for r in ex.get("ds_inventory", []) if r["on_hand"] < r["reorder_point"]]
        parts.append("Items below reorder point: " + ", ".join(
            f"{r['item']} at {r['warehouse']} (on hand {r['on_hand']}, reorder {r['reorder_point']}, short by {r['reorder_point']-r['on_hand']})" for r in result)
                     or "No items are below reorder point.")
        conf = "high" if result else "medium"
    elif state["intent"] == "supplier_risk":
        result = ex.get("ds_suppliers", [])
        risky = [s for s in result if s["risk_tier"] == "high"]
        parts.append("High-risk suppliers: " + ", ".join(f"{s['name']} ({s['supplier_id']}, port {s['primary_port']})" for s in risky)
                     + f". Total suppliers reviewed: {len(result)}.")
        conf = "medium"
    elif state["intent"] == "restricted_pricing":
        result = ex.get("ds_supplier_pricing", [])
        parts.append("Confidential pricing rows: " + str(result)); conf = "high"
    elif state["intent"] == "open_purchase_orders":
        result = pos
        parts.append(f"{len(pos)} open PO(s): " + ", ".join(
            f"{p['po_id']} {suppliers.get(p['supplier_id'], {}).get('name', p['supplier_id'])} {p['item']} due {p['due_date']}" for p in pos))
        conf = "high"
    else:  # supplier_overview
        result = list(suppliers.values())
        parts.append(f"{len(result)} suppliers: " + ", ".join(
            f"{s['name']} ({s['region']}, {s['primary_port']}, risk {s['risk_tier']})" for s in result))
        conf = "medium"
    return " ".join(parts), result, caveats, conf


def node_format(state: AnalystState) -> AnalystState:
    text, result, caveats, conf = _compose(state)
    answer = AnalystAnswer(
        question=state["question"], answer=text, result=result, data_lineage=state["lineage"],
        caveats=caveats, confidence=conf, intent=state["intent"],
        refused=bool(state.get("refused")), refusal_reason=state.get("refusal_reason", ""),
        review_status="approved" if (state.get("auto_approve") and not state.get("refused")) else "pending")
    ok, _ = guardrails.check_lineage(answer)  # Day-9: lineage re-checked before release
    assert ok, "lineage guardrail tripped"
    state["answer"] = answer
    state["trace"].append(f"format: AnalystAnswer built (confidence={conf}, {len(result)} result rows, {len(state['lineage'])} lineage)")
    return state


# ---------------------------------------------------------------- review (human gate)
def node_review(state: AnalystState) -> AnalystState:
    a = state["answer"]
    if state.get("review_decision"):
        a.review_status = state["review_decision"]
    state["trace"].append(
        f"analyst-review: status={a.review_status}"
        + (" (auto_approve = simulated reviewer, headless only)" if state.get("auto_approve") else " — awaiting human analyst in UI/CLI"))
    return state


def build_graph():
    g = StateGraph(AnalystState)
    for name, fn in [("parse_question", node_parse), ("identify_ontologies", node_identify),
                     ("construct_query_plan", node_plan), ("execute_queries", node_execute),
                     ("format_answer_with_lineage", node_format), ("analyst_review", node_review)]:
        g.add_node(name, fn)
    order = ["parse_question", "identify_ontologies", "construct_query_plan",
             "execute_queries", "format_answer_with_lineage", "analyst_review"]
    g.add_edge(START, order[0])
    for a, b in zip(order, order[1:]):
        g.add_edge(a, b)
    g.add_edge(order[-1], END)
    return g.compile()


GRAPH = build_graph()


def run_question(question: str, user_role: str = "analyst", auto_approve: bool = False) -> tuple[AnalystAnswer, dict]:
    final = GRAPH.invoke({"question": question, "user_role": user_role,
                          "auto_approve": auto_approve, "trace": []})
    return final["answer"], final
