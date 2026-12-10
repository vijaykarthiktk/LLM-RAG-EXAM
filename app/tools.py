"""
tools.py — Day 5: LangChain tools.

WHAT: Four @tool functions the agent can call. Each wraps one MCP-server
      capability (in this single-process demo they call the same store the
      MCP server uses; scripts/mcp_client_demo.py proves the real MCP path).
WHY: LangChain/LangGraph agents act by calling tools. Wrapping capabilities
     as named tools makes the agent's behaviour inspectable — the Streamlit
     "step trace" is literally the list of tool calls made.
"""
from __future__ import annotations
from langchain_core.tools import tool
from .store import STORE


@tool
def ontology_traversal_tool(object_type: str) -> str:
    """Traverse ontology Links from an Object Type. Input e.g. 'Supplier'."""
    links = STORE.traverse_links(object_type)
    obj = STORE.get_object(object_type)
    if not obj:
        return f"No ontology object named '{object_type}'. Known: {list(STORE.objects)}"
    s = f"{object_type} (dataset {obj['dataset_id']}, key {obj['primary_key']}). Links: "
    s += "; ".join(f"{l['from']} -{l['name']}-> {l['to']} via {l['via']}" for l in links) or "none"
    return s


@tool
def dataset_lookup_tool(keyword: str) -> str:
    """Find datasets by keyword (name/object/description). Input e.g. 'port' or 'inventory'."""
    k = keyword.lower()
    hits = [d for d in STORE.list_datasets()
            if k in d["name"].lower() or k in d["object_type"].lower() or k in d["description"].lower()]
    return "\n".join(f"{d['dataset_id']} ({d['object_type']}) owner={d['owner']} roles={d['access_roles']} rows={d['record_count']}"
                     for d in hits) or f"No dataset matches '{keyword}'"


@tool
def query_execution_tool(dataset_id: str, role: str = "analyst") -> str:
    """Execute a read-only query on a dataset (all rows, capped). Role is access-checked."""
    ds = STORE.get_dataset(dataset_id)
    if not ds:
        return f"Unknown dataset {dataset_id}"
    if role not in ds["access_roles"]:
        return f"ACCESS DENIED for role {role} on {dataset_id}"
    rows = STORE.query(dataset_id, {}, limit=10)
    return f"{dataset_id}: {len(rows)} sample rows: {rows[:3]}"


@tool
def result_formatting_tool(question: str) -> str:
    """Reminder/tool for the formatting step: answers must carry lineage + caveats."""
    return (f"Format rule for: '{question}' — output AnalystAnswer with answer text, "
            "structured result rows, >=1 DataLineage entry, caveats, confidence.")


LANGCHAIN_TOOLS = [ontology_traversal_tool, dataset_lookup_tool,
                   query_execution_tool, result_formatting_tool]
