# Palantir Foundry — Analyst Query Agent (Case Study 50)

**B.Tech CSE 2024–28 · LLMs, RAG & Agentic AI · Days 5, 6, 8, 9**

A business user asks: *"Which suppliers have exposure to the port strike given our current
open POs and alternative-sourcing options?"* Today a data engineer must hand-build a pipeline.
This project replaces that with an agent that **reasons across a Foundry-style ontology**,
executes read-only queries, and returns a typed answer with **full data lineage** — after a
human analyst approves it.

![Architecture](docs/screenshots/diagram_architecture.png)

---

## 1. The 30-second explanation (for viva / exam)

| Concept (syllabus day) | Where it is | One-line explanation |
|---|---|---|
| **MCP server** (Day 8) | `app/mcp_server.py` | Custom MCP server exposing 6 **read-only** tools: ontology, links, datasets, query. Any MCP client can use Foundry data through one governed door. |
| **LangChain tools** (Day 5) | `app/tools.py` | `@tool` wrappers (`ontology_traversal_tool`, `dataset_lookup_tool`, `query_execution_tool`, `result_formatting_tool`). The identify step actually calls the traversal tool; calls appear in the trace. |
| **LangGraph** (Day 8) | `app/graph.py` | State machine: `parse → identify → plan → execute → format → analyst-review`. State is one dict; nodes are 6 testable functions; edges are fixed. |
| **Pydantic AI types** (Day 6) | `app/schemas.py` | `AnalystAnswer(question, answer, result, data_lineage, caveats, confidence)` — the exact shape a Pydantic-AI agent would declare as `output_type`. Here it is LangGraph's output contract. |
| **Guardrails** (Day 9) | `app/guardrails.py` + validators | (1) lineage mandatory — the *type itself* refuses to validate without it; (2) access scope checked **before** execution and again server-side in MCP; (3) no mutation — `Query.operation` can only be `"read"`, mutations refused, MCP has no write tool; (4) every decision audit-logged. |

**Key design choice, stated honestly:** the "brain" (parse/identify/plan) uses transparent
keyword rules, **not an LLM call**. That means the demo runs offline with no API key, and every
decision is visible in the step trace. Swapping in a real LLM later means replacing only
`node_parse` with a Pydantic-AI structured call — the graph, guardrails and schemas don't change.

---

## 2. How to run (pick any one)

> ⚠️ **macOS / Homebrew Python:** never run bare `pip install` / `pip3 install` — you will hit
> `command not found: pip` or `error: externally-managed-environment` (PEP 668), and bare
> `streamlit` will not exist either. Always work **inside the project venv** (`.venv`), where
> `pip`/`streamlit`/`python` resolve to the project's own copies. A ready `.venv` with all
> dependencies already installed is included — or use the one-click launcher:
>
> ```bash
> ./run.sh            # Streamlit UI   (./run.sh demo|eval|test|mcp for the others)
> ```

```bash
# Manual way (same thing, step by step):
source .venv/bin/activate          # terminal prompt should show (.venv)
pip install -r requirements.txt    # only needed on a FRESH machine without .venv:
                                   # python3 -m venv .venv  first, then activate, then this

# A) Streamlit UI  ← main deliverable
streamlit run app/streamlit_app.py

# B) CLI demo (headline question + both refusals, no UI needed)
python scripts/demo_cli.py

# C) Prove the MCP server over the real protocol
python scripts/mcp_client_demo.py

# D) Eval set (10 ground-truth questions)
python scripts/run_eval.py        # → 10/10 PASS, writes evals/eval_results.json

# E) Smoke tests
python tests/smoke_test.py
```

No `.env` / API key is required. (See `.env.example`.)

### Try these in the UI
1. Headline question (sample #1) → 4 exposed POs, 3 suppliers, alternatives, low-buffer warning.
2. Role = `analyst`, ask *"What is the confidential unit price…?"* → **⛔ refused**.
   Switch role to `finance` → same question **allowed**.
3. Ask *"Delete supplier S01"* → **⛔ refused** (no-mutation).
4. Look at the **Audit Log** tab — steps 1–3 are all recorded there.

---

## 3. The sample Foundry world (`data/`)

![Ontology](docs/screenshots/diagram_ontology.png)

| Object | Dataset | Rows | Roles allowed |
|---|---|---|---|
| Supplier | `ds_suppliers` | 6 | analyst, viewer, finance |
| PurchaseOrder | `ds_purchase_orders` | 8 | analyst, finance |
| Shipment | `ds_shipments` | 7 | analyst, finance |
| Port | `ds_ports` | 3 (PORT-LB on **strike**) | analyst, viewer, finance |
| Inventory | `ds_inventory` | 5 | analyst, viewer, finance |
| AlternativeSourcing | `ds_alt_sourcing` | 6 | analyst, finance |
| SupplierPricingConfidential | `ds_supplier_pricing` | 4 | **finance only** 🔒 |

Ontology documentation: `data/ontology.json` (objects, properties, primary keys, links) and
`data/datasets.json` (owner, `updated_at`, access roles per dataset).

**Headline reasoning chain:** `Port(strike_flag=strike)` → `Shipment(blocked_at_port)` →
`PurchaseOrder(status=open)` → `Supplier` names → `AlternativeSourcing` backups →
`Inventory` buffer check. That is exactly what the trace in §5 shows the agent doing.

---

## 4. How one question flows (worked example)

```
Q: "Which suppliers have exposure to the port strike given our current open POs
    and alternative-sourcing options?"   (role=analyst)

parse-question     flags={strike, alt, open_po}            intent=port_strike_exposure
identify           Supplier -(supplies)-> PurchaseOrder -(shipped_via)-> Shipment -(arrives_at)-> Port
                   Supplier -(has_backup)-> AlternativeSourcing        [LangChain tool call]
construct-plan     Q1 ds_ports {strike_flag=strike}
                   Q2 ds_shipments {status=blocked_at_port}
                   Q3 ds_purchase_orders {status=open}
                   Q4 ds_suppliers {}   Q5 ds_alt_sourcing {}   Q6 ds_inventory {}
execute            guardrail: role=analyst ∈ access_roles for all 6 datasets? ✓
                   Q1→1 row  Q2→3  Q3→7  Q4→6  Q5→6  Q6→5   (+ audit-log entry)
format             join rows across datasets → AnalystAnswer(confidence=high, 6× DataLineage)
analyst-review     status=PENDING  →  a human clicks Approve before business use
```

**Answer produced:** *4 open POs exposed (PO-1001 Pacific Components, PO-1002 Great Lakes
Electronics, PO-1003 + PO-1006 Busan Precision) via Port of Long Beach; backups incl.
Great Lakes (14d, cap 4000) and Texan Steel (12d, cap 2500) for circuit_board — with the
caveat the agent itself computes: **alt capacity 4000 < exposed quantity 5000**.*

That capacity caveat is the difference between a demo and an analyst tool: the agent doesn't
just list data, it checks the numbers against each other and says so.

---

## 5. Guardrails — exactly how each works

1. **Lineage enforcement** — `AnalystAnswer` has a Pydantic `model_validator` that rejects any
   answer with zero `DataLineage` entries; `node_format` re-checks before release. Each entry
   records: query id, dataset, object, **filter**, row count, retrieved-at, dataset owner +
   `updated_at`. Even *refusals* carry a lineage entry describing the denied attempt.
2. **Access scope** — `guardrails.check_access(plan, role)` runs **before** any query executes
   and denies the whole plan if any dataset is out of scope. The MCP server repeats the check
   server-side (`execute_query(..., role=...)`) — the server never trusts the client.
3. **No mutation** — three layers: `Query.operation: Literal["read"]` (a write query cannot
   even be constructed), keyword refusal in `guardrails.detect_mutation`, and an MCP tool
   surface with **no write tool at all**.
4. **Audit log** — every allowed *and* denied decision appends one JSON line to
   `audit/audit_log.jsonl` (role, question, datasets, decision, detail).

---

## 6. Evaluation (10 ground-truth questions)

`evals/eval_questions.json` — each item has the question, role, `expect_refused`,
`answer_contains` substrings, `expected_datasets` (must appear in lineage), and a written
`ground_truth`. `scripts/run_eval.py` scores refusal + content + lineage-dataset coverage.

**Result: 10/10 PASS** (incl. Q6 analyst-pricing refusal, Q7 finance-pricing allowed,
Q8 mutation refusal, Q10 viewer-cannot-read-POs refusal). See `evals/eval_results.json`.

---

## 7. Project map

```
app/
  schemas.py        Pydantic: Query, QueryPlan, DataLineage, AnalystAnswer, AuditEntry   (Day 6)
  store.py          Foundry dataset layer: ontology/datasets loader, read-only query()
  guardrails.py     access scope · no-mutation · lineage check · audit log                (Day 9)
  mcp_server.py     custom MCP server (FastMCP): 6 read-only tools + ontology resource   (Day 8)
  tools.py          LangChain @tool wrappers                                              (Day 5)
  graph.py          LangGraph: 6 nodes + AnalystAnswer composition + human review gate    (Day 8)
  streamlit_app.py  UI: query tab (+Approve/Reject) · ontology tab · audit tab · eval tab
data/               ontology.json, datasets.json, 7 CSVs (incl. 1 restricted)
evals/              eval_questions.json (10) · eval_results.json (last run)
scripts/            demo_cli.py · mcp_client_demo.py · run_eval.py
tests/              smoke_test.py (6 asserts, no pytest needed)
docs/               capture_screenshots.py · make_diagrams.py · generate_pdf.py · screenshots/
audit/              audit_log.jsonl (written at runtime)
output/             CaseStudy50_Palantir_Foundry_Analyst_Agent.pdf  ← full report with screenshots
```

## 8. Limitations (say these in viva — examiners respect them)

- Keyword parser, not an LLM: paraphrases outside the keyword lists fall back to
  `supplier_overview`. Extension path is documented in `graph.py` (one node swap).
- Access model is role-based and in-memory; production Foundry would use real
  dataset permissions, row-level security and an append-only audit store.
- `auto_approve=True` exists **only** for headless eval/CLI; the UI always starts at `pending`.
- MCP is pinned `<2` because the code uses the widely-taught FastMCP API (`mcp>=2` renamed it).

## 9. Regenerating the PDF report & screenshots

```bash
python docs/make_diagrams.py          # architecture + ontology diagrams
python docs/capture_screenshots.py    # real CLI/MCP/eval outputs + live Streamlit shots (Playwright)
python docs/generate_pdf.py           # → output/CaseStudy50_Palantir_Foundry_Analyst_Agent.pdf
```
