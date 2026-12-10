"""Generate the PDF documentation report (ReportLab Platypus).

Run AFTER capture_screenshots.py + make_diagrams.py:
    python docs/generate_pdf.py   ->  output/CaseStudy50_Palantir_Foundry_Analyst_Agent.pdf
All screenshots embedded are real captures of this codebase running.
"""
import json
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Image, Table,
                                TableStyle, PageBreak, KeepTogether, HRFlowable)

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / "docs" / "screenshots"
OUT = ROOT / "output" / "CaseStudy50_Palantir_Foundry_Analyst_Agent.pdf"
OUT.parent.mkdir(parents=True, exist_ok=True)

ss = getSampleStyleSheet()
H1 = ParagraphStyle("H1x", parent=ss["Heading1"], fontSize=17, leading=21, textColor=colors.HexColor("#0f172a"), spaceBefore=14, spaceAfter=7)
H2 = ParagraphStyle("H2x", parent=ss["Heading2"], fontSize=13, leading=16, textColor=colors.HexColor("#0369a1"), spaceBefore=12, spaceAfter=5)
BODY = ParagraphStyle("Bx", parent=ss["BodyText"], fontSize=10.5, leading=15, alignment=TA_JUSTIFY, spaceAfter=6)
SMALL = ParagraphStyle("Sx", parent=BODY, fontSize=9, leading=12.5)
CAP = ParagraphStyle("Cx", parent=ss["Normal"], fontSize=9, leading=12, alignment=TA_CENTER, textColor=colors.HexColor("#475569"), spaceBefore=4, spaceAfter=10)
CELL = ParagraphStyle("cell", parent=ss["Normal"], fontSize=8.8, leading=11.5)
CODE = ParagraphStyle("code", parent=ss["Code"], fontSize=8.6, leading=11.5, leftIndent=6, backColor=colors.HexColor("#f1f5f9"), borderPadding=6, spaceAfter=8)
TITLE = ParagraphStyle("T", parent=ss["Title"], fontSize=26, leading=30, textColor=colors.HexColor("#0f172a"))
SUB = ParagraphStyle("S", parent=ss["Normal"], fontSize=13, leading=18, alignment=TA_CENTER, textColor=colors.HexColor("#0369a1"))


def P(t, style=BODY): return Paragraph(t, style)
def img(name, caption, w_mm=172):
    p = SHOTS / name
    if not p.exists(): return P(f"[screenshot missing: {name}]", CAP)
    from PIL import Image as PILImage
    iw, ih = PILImage.open(p).size
    w = w_mm * mm; h = w * ih / iw
    return KeepTogether([Image(str(p), width=w, height=h), P(caption, CAP)])


def table(headers, rows, widths):
    data = [[Paragraph(f"<b>{h}</b>", CELL) for h in headers]] + \
           [[Paragraph(str(c), CELL) for c in r] for r in rows]
    t = Table(data, colWidths=[w * mm for w in widths], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f172a")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f1f5f9")]),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#cbd5e1")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"), ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4), ("LEFTPADDING", (0, 0), (-1, -1), 5)]))
    return t


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8); canvas.setFillColor(colors.HexColor("#64748b"))
    canvas.drawString(15 * mm, 12 * mm, "Case Study 50 — Palantir Foundry Analyst Query Agent  ·  B.Tech CSE LLMs, RAG & Agentic AI")
    canvas.drawRightString(195 * mm, 12 * mm, f"Page {doc.page}")
    canvas.restoreState()


story = []
# ---- cover ----
story += [Spacer(1, 38 * mm), P("Palantir Foundry", TITLE),
          P("Analyst Query Agent", ParagraphStyle("t2", parent=TITLE, textColor=colors.HexColor("#0369a1"))),
          Spacer(1, 6 * mm), P("Case Study 50 — LLMs, RAG &amp; Agentic AI (Days 5, 6, 8, 9)", SUB),
          Spacer(1, 10 * mm),
          P("A governed multi-dataset question-answering agent over a Foundry-style ontology:<br/>"
            "custom <b>MCP server</b> · <b>LangChain tools</b> · <b>LangGraph</b> state machine · "
            "<b>Pydantic AnalystAnswer</b> · lineage/access/no-mutation <b>guardrails</b> · Streamlit UI · 10-question eval", BODY),
          Spacer(1, 8 * mm),
          table(["Deliverable (brief)", "Implemented as", "Where"],
                [["Custom MCP server (ontology + datasets + query)",
                  "FastMCP server, 6 read-only tools + ontology resource; proven over real stdio MCP client",
                  "app/mcp_server.py · scripts/mcp_client_demo.py"],
                 ["LangGraph query-plan workflow",
                  "6-node state machine incl. human analyst-review gate", "app/graph.py"],
                 ["Guardrails: lineage, access scope, no-mutation, audit",
                  "Pydantic validator + pre-execution checks + server-side MCP check + JSONL audit",
                  "app/guardrails.py · app/schemas.py · audit/"],
                 ["Pydantic schemas Query / DataLineage / AnalystAnswer",
                  "Typed contracts used by graph, UI and eval", "app/schemas.py"],
                 ["Streamlit UI (question input + answer browser)",
                  "4 tabs: Query (+Approve/Reject) · Ontology · Audit · Evaluation", "app/streamlit_app.py"],
                 ["Eval set: 10 business questions + ground truth",
                  "<b>10/10 PASS</b> (content + refusal + lineage-dataset checks)", "evals/ · scripts/run_eval.py"],
                 ["README + ontology documentation", "README.md §3 + this report §3", "README.md · data/ontology.json"]],
                [58, 66, 48]),
          Spacer(1, 6 * mm),
          P("<b>Headline demo:</b> “Which suppliers have exposure to the port strike given our current open POs "
            "and alternative-sourcing options?” → 3 suppliers / 4 open POs exposed via Port of Long Beach, "
            "backup options with lead times, low-buffer-stock warning, and an auto-computed caveat "
            "(“alt capacity 4000 &lt; exposed quantity 5000”) — every claim traceable to a lineage entry.", BODY),
          PageBreak()]

# ---- 1 problem ----
story += [P("1. Problem &amp; objectives", H1),
          P("Palantir Foundry users ask business questions that require reasoning across multiple "
            "ontologies and datasets — e.g. port-strike exposure given open purchase orders and "
            "alternative-sourcing options. The current workflow needs a data engineer to translate "
            "each question into a pipeline. This agent democratises analytical access <b>without "
            "sacrificing governance</b>: it reasons over the ontology layer, executes only read-only "
            "queries, attaches full data lineage to every answer, enforces the caller's access scope, "
            "refuses mutations, audit-logs everything, and requires a human analyst's approval "
            "before the answer is used for business decisions.", BODY),
          P("Syllabus mapping", H2),
          table(["Day / concept", "Implementation", "File"],
                [["Day 5 — Agents + tools (LangChain)", "Four @tool wrappers; the identify node calls <font face='Courier'>ontology_traversal_tool</font> and the call is recorded in the step trace shown in the UI", "app/tools.py"],
                 ["Day 6 — Pydantic AI (typed output)", "<font face='Courier'>AnalystAnswer / Query / DataLineage</font> BaseModels — the same contract a Pydantic-AI agent declares as <font face='Courier'>output_type</font>", "app/schemas.py"],
                 ["Day 8 — LangGraph + MCP", "6-node <font face='Courier'>StateGraph</font> with human-review gate; custom FastMCP server with 6 tools + 1 resource", "app/graph.py · app/mcp_server.py"],
                 ["Day 9 — Guardrails", "Lineage-mandatory validator, pre-execution &amp; server-side access checks, no-mutation layers, JSONL audit of allow + deny", "app/guardrails.py"]],
                [42, 92, 38]),
          P("Design honesty note (say this in viva): the parse/identify/plan “brain” uses transparent "
            "keyword rules rather than an LLM call, so the system runs offline with no API key and "
            "every decision is traceable. Replacing <font face='Courier'>node_parse</font> with a Pydantic-AI "
            "structured LLM call is the documented extension — graph, guardrails and schemas are unchanged.", BODY),
          P("2. Architecture", H1),
          img("diagram_architecture.png", "Figure 1 — Architecture: user → LangGraph agent → MCP server → Foundry store, with Pydantic types, guardrails, human review, audit log and eval harness around the core path."),
          P("The MCP server is the single governed door to Foundry data: the LangGraph agent calls it "
            "(in-process in this demo the graph uses the same store functions), and any external MCP "
            "client (IDE, Claude Desktop, another agent) gets exactly the same read-only, access-checked "
            "surface. <font face='Courier'>scripts/mcp_client_demo.py</font> proves the external path over "
            "real MCP stdio transport (Figure 3 in §6).", BODY),
          PageBreak()]

# ---- 3 ontology ----
story += [P("3. Ontology sample documentation", H1),
          P("A Foundry <b>ontology</b> models the business, not the tables: <b>Object Types</b> are "
            "real-world entities, <b>Links</b> are relationships, and each Object Type is backed by a "
            "<b>Dataset</b> with an owner, freshness timestamp and access roles. The agent reasons over "
            "objects/links (“Suppliers exposed via blocked shipments”) instead of emitting SQL — which "
            "is why lineage can name business meaning, not just table names.", BODY),
          img("diagram_ontology.png", "Figure 2 — Sample ontology: 7 Object Types and the Links the headline question traverses (Port → Shipment → PurchaseOrder → Supplier → AlternativeSourcing / Inventory)."),
          table(["Object Type", "Dataset (rows)", "Primary key · key properties", "Access roles"],
                [["Supplier", "ds_suppliers (6)", "supplier_id · name, region, primary_port, risk_tier", "analyst, viewer, finance"],
                 ["PurchaseOrder", "ds_purchase_orders (8)", "po_id · supplier_id, item, quantity, status, due_date, value_usd", "analyst, finance"],
                 ["Shipment", "ds_shipments (7)", "shipment_id · po_id, port_id, status, eta_date", "analyst, finance"],
                 ["Port", "ds_ports (3)", "port_id · port_name, country, status, strike_flag", "analyst, viewer, finance"],
                 ["Inventory", "ds_inventory (5)", "item · warehouse, on_hand, reorder_point", "analyst, viewer, finance"],
                 ["AlternativeSourcing", "ds_alt_sourcing (6)", "supplier_id+item · alternative_supplier_id, lead_time_days, capacity_units", "analyst, finance"],
                 ["SupplierPricingConfidential (locked)", "ds_supplier_pricing (4)", "supplier_id+item · confidential_unit_price_usd, discount_pct", "<b>finance only</b>"]],
                [42, 38, 62, 30]),
          Spacer(1, 3 * mm),
          table(["Link", "Meaning (used by the agent)"],
                [["Supplier —supplies→ PurchaseOrder (supplier_id)", "“open POs per supplier”"],
                 ["PurchaseOrder —shipped_via→ Shipment (po_id)", "“status of a PO's shipment”"],
                 ["Shipment —arrives_at→ Port (port_id)", "“is this shipment's port on strike?”"],
                 ["Supplier —primary_port→ Port (primary_port)", "“exposed even before the shipment is blocked”"],
                 ["PurchaseOrder —replenishes→ Inventory (item)", "“buffer stock for this item?”"],
                 ["Supplier —has_backup→ AlternativeSourcing → Supplier", "“qualified backup + lead time + capacity”"]],
                [72, 100]),
          P("Source of truth: <font face='Courier'>data/ontology.json</font> (objects/links) and "
            "<font face='Courier'>data/datasets.json</font> (owner, updated_at, access_roles); rows live in "
            "the seven CSVs in <font face='Courier'>data/</font>. PORT-LB (<i>Port of Long Beach</i>) carries "
            "<font face='Courier'>strike_flag=strike</font> — the fact the headline question hinges on.", BODY),
          PageBreak()]

# ---- 4 how it works ----
story += [P("4. How it runs — the LangGraph state machine", H1),
          table(["Node", "Input → output", "What actually happens"],
                [["1. parse-question", "question → flags, intent", "Keyword flags (strike, alt, inventory, risk, restricted, mutation…) mapped to an intent label; mutation detected here, before any planning."],
                 ["2. identify-relevant-ontologies", "intent → objects", "Matches question keywords to Object Types, then calls LangChain <font face='Courier'>ontology_traversal_tool</font> per object; link traversal recorded in trace."],
                 ["3. construct-query-plan", "objects → QueryPlan", "Builds typed <font face='Courier'>Query</font> steps (dataset + filters + reason). The plan is inspectable <i>before</i> anything executes."],
                 ["4. execute-queries", "plan → rows + lineage", "Guardrail check_access() first; then each step runs as a read-only equality-filter query; one DataLineage per step; audit entry written."],
                 ["5. format-answer-with-lineage", "rows → AnalystAnswer", "Joins rows across datasets along ontology Links, composes the answer from real rows only, computes caveats + confidence, validates lineage."],
                 ["6. analyst-review", "draft → approved/rejected", "<b>Human gate.</b> Default status is <i>pending</i>; a human approves in the UI before business use. <font face='Courier'>auto_approve</font> exists only for headless eval/CLI and is labelled “simulated reviewer”."]],
                [38, 38, 96]),
          Spacer(1, 3 * mm),
          P("<b>State</b> (<font face='Courier'>AnalystState</font>, a TypedDict) carries question, role, flags, "
            "intent, relevant objects, query plan, executed rows, lineage, the AnalystAnswer, refusal "
            "info and the human-readable <font face='Courier'>trace</font> — the trace is what the Streamlit "
            "“LangGraph step trace” panel and Figure 3 display. <b>Edges</b> are linear by design: refusals "
            "still flow to <i>format</i> so that even a refusal is a typed, lineage-carrying, auditable "
            "AnalystAnswer instead of an exception or free-text error.", BODY),
          P("Worked example — headline question", H2),
          P("<font face='Courier'>parse: flags={strike, alt, open_po} → intent=port_strike_exposure<br/>"
            "identify: Supplier→PurchaseOrder→Shipment→Port, Supplier→AlternativeSourcing (tool calls)<br/>"
            "plan: Q1 ds_ports{strike_flag=strike} · Q2 ds_shipments{status=blocked_at_port} · "
            "Q3 ds_purchase_orders{status=open} · Q4 ds_suppliers · Q5 ds_alt_sourcing · Q6 ds_inventory<br/>"
            "execute: access check ✓ → 1 / 3 / 7 / 6 / 6 / 5 rows, 6 lineage entries, audit-logged<br/>"
            "format: 4 exposed open POs (PO-1001, PO-1002, PO-1003, PO-1006); backups listed; "
            "caveat computed — circuit_board alt capacity 4000 &lt; exposed 5000; confidence=high<br/>"
            "review: pending → human clicks Approve in the UI</font>", CODE),
          P("5. Pydantic schemas &amp; guardrails", H1),
          table(["Schema", "Fields", "Guardrail it encodes"],
                [["<font face='Courier'>Query</font>", "query_id, dataset_id, object_type, filters, reason, operation", "<font face='Courier'>operation: Literal['read']</font> — a mutation query <i>cannot be constructed</i>"],
                 ["<font face='Courier'>QueryPlan</font>", "question, intent, steps[], relevant_objects[]", "Plan-before-execute: analyst can audit intent before any data moves"],
                 ["<font face='Courier'>DataLineage</font>", "query_id, dataset, object, filters, row_count, retrieved_at, owner, dataset_updated_at", "Full provenance per step; reproduced verbatim in the UI lineage table"],
                 ["<font face='Courier'>AnalystAnswer</font>", "question, answer, result[], data_lineage[], caveats[], confidence, refused, review_status", "<b>model_validator:</b> zero lineage entries → validation error, answer cannot exist"],
                 ["<font face='Courier'>AuditEntry</font>", "timestamp, role, question, datasets, decision, detail", "Allow <i>and</i> deny decisions persisted to audit/audit_log.jsonl"]],
                [36, 68, 68]),
          Spacer(1, 2 * mm),
          P("<b>Access scope</b> is enforced twice: <font face='Courier'>check_access(plan, role)</font> in the "
            "graph <i>before</i> execution (whole plan denied if any dataset is out of scope), and again "
            "server-side inside the MCP <font face='Courier'>execute_query</font> tool — the server never trusts "
            "the client. <b>No-mutation</b> has three layers (typed read-only Query, keyword refusal, zero "
            "write tools in MCP). <b>Confidence</b>: high = multi-dataset corroboration with rows returned; "
            "medium = single-dataset/overview; low = refusal or no rows — and the caveats list always "
            "states snapshot freshness and the capacity-shortfall checks.", BODY),
          PageBreak()]

# ---- 6 MCP ----
story += [P("6. Custom MCP server", H1),
          P("Run it standalone: <font face='Courier'>python -m app.mcp_server</font> (stdio transport). "
            "Tools (all read-only):", BODY),
          table(["MCP tool", "Purpose"],
                [["<font face='Courier'>list_ontology_objects()</font>", "List the 7 Object Types"],
                 ["<font face='Courier'>get_ontology_object(object_type)</font>", "Properties, primary key, backing dataset for one object"],
                 ["<font face='Courier'>traverse_links(from_object)</font>", "Ontology traversal: Links leaving an object"],
                 ["<font face='Courier'>list_datasets()</font> / <font face='Courier'>get_dataset_metadata(dataset_id)</font>", "Dataset owner, updated_at, access_roles, record_count"],
                 ["<font face='Courier'>execute_query(dataset_id, filters, role)</font>", "Read-only filtered query returning rows <b>plus lineage metadata</b>; refuses out-of-scope roles server-side"],
                 ["Resource <font face='Courier'>ontology://objects</font>", "Whole ontology as a readable MCP resource"]],
                [72, 100]),
          P("Note: <font face='Courier'>requirements.txt</font> pins <font face='Courier'>mcp&gt;=1.0,&lt;2</font> "
            "because the code uses the FastMCP API that mcp 2.x renamed to MCPServer.", BODY),
          img("screenshot_2_mcp_client.png", "Figure 3 — Real MCP client ↔ server over stdio: tool discovery, ontology listing, link traversal, a strike-port query with lineage, and a server-side ACCESS DENIED for analyst on finance-only pricing. (scripts/mcp_client_demo.py)"),
          PageBreak()]

# ---- 7 screenshots ----
story += [P("7. Screenshots — the system working", H1),
          P("All images below are captures of this codebase running (CLI outputs rendered from real "
            "stdout; Streamlit shots are a live browser session, Figure 4→5). Command under each "
            "figure reproduces it.", BODY),
          img("screenshot_1_cli_demo.png", "Figure 4 — CLI demo (python scripts/demo_cli.py): Case 1 headline multi-dataset answer with 6 lineage entries + capacity caveat; Case 2 access-scope refusal; Case 3 no-mutation refusal. Look for the trace lines — that is the LangGraph executing node by node."),
          img("screenshot_5_streamlit_result.png", "Figure 5 — Streamlit UI after running the headline question: intent/confidence/review metrics, the composed answer, and (below the fold) the mandatory lineage table, result rows, caveats, step trace and Approve/Reject human gate.  (streamlit run app/streamlit_app.py)", 172),
          img("screenshot_4_streamlit_home.png", "Figure 6 — Streamlit home: role selector (access-scope demo), sample questions, and the four tabs (Analyst Query · Ontology & Datasets · Audit Log · Evaluation).", 172),
          PageBreak()]

# ---- 8 eval ----
eval_items = json.loads((ROOT / "evals" / "eval_questions.json").read_text())
rows = [[f"Q{i['id']}", i["question"], i.get("role", "analyst"),
         "REFUSED" if i.get("expect_refused") else "answered", i["ground_truth"]] for i in eval_items]
story += [P("8. Evaluation — 10 business questions with ground truth", H1),
          P("Each eval item checks three things: refusal behaviour matches expectation, every "
            "<font face='Courier'>answer_contains</font> ground-truth substring is present in the answer, and "
            "every <font face='Courier'>expected_datasets</font> entry appears in the answer's lineage — "
            "i.e. the agent must not only say the right thing, it must <i>prove</i> it with the right data.", BODY),
          table(["#", "Question", "Role", "Expected", "Ground truth"], rows, [8, 58, 18, 20, 68]),
          Spacer(1, 3 * mm),
          img("screenshot_3_eval.png", "Figure 7 — python scripts/run_eval.py → SCORE: 10/10 PASS, including the three refusal cases (Q6 analyst-pricing, Q8 mutation, Q10 viewer-POs) and the finance-allowed positive control (Q7).", 150),
          P("9. How to run", H1),
          P("<font face='Courier' size='9'>python3 -m venv .venv &amp;&amp; source .venv/bin/activate<br/>"
            "pip install -r requirements.txt<br/>"
            "streamlit run app/streamlit_app.py&nbsp;&nbsp;# UI (main deliverable)<br/>"
            "python scripts/demo_cli.py&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;# CLI: headline + both refusals<br/>"
            "python scripts/mcp_client_demo.py&nbsp;# MCP protocol proof<br/>"
            "python scripts/run_eval.py&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;# 10/10 ground-truth evals<br/>"
            "python tests/smoke_test.py&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;# 6 asserts: lineage, access, mutation, gate<br/>"
            "python docs/generate_pdf.py&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;# regenerate this report</font>", CODE),
          P("No API key / .env required — the agent is fully offline. Suggested live demo order: "
            "(1) headline question in the UI → lineage table + capacity caveat; "
            "(2) analyst asks for confidential pricing → refusal; switch role to finance → allowed; "
            "(3) “Delete supplier S01” → refusal; (4) open the Audit Log tab and show all three decisions.", BODY),
          P("10. Limitations &amp; extensions", H1),
          P("• <b>Parser:</b> keyword rules, not an LLM — unseen paraphrases degrade to "
            "<font face='Courier'>supplier_overview</font>. Extension: replace <font face='Courier'>node_parse</font> "
            "with a Pydantic-AI call returning the intent enum (Day 6 output_type = our schemas).<br/>"
            "• <b>Access model:</b> role-based, in-memory store. Production: real Foundry dataset "
            "permissions, row-level security, append-only audit store.<br/>"
            "• <b>Human gate:</b> UI always starts <font face='Courier'>pending</font>; "
            "<font face='Courier'>auto_approve</font> is headless-only and labelled simulated.<br/>"
            "• <b>Natural extensions:</b> LLM answer narration over the same AnalystAnswer contract; "
            "MCP resources per dataset; streaming tokens in Streamlit; LangSmith tracing of graph nodes.", BODY),
          Spacer(1, 4 * mm), HRFlowable(width="100%", color=colors.HexColor("#cbd5e1")),
          P("<b>Outcomes delivered:</b> multi-dataset answers in seconds (vs a data-engineer pipeline) · "
            "full data lineage per answer · access scope enforced client- and server-side · no mutations "
            "possible by construction · every decision audit-logged · human analyst review before business use.", BODY)]

doc = SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=14 * mm, rightMargin=14 * mm, topMargin=16 * mm, bottomMargin=16 * mm,
                        title="Case Study 50 — Palantir Foundry Analyst Query Agent", author="B.Tech CSE LLMs, RAG & Agentic AI")
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print("PDF ->", OUT)
