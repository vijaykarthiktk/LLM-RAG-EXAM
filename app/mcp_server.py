"""
mcp_server.py — Day 8: CUSTOM MCP SERVER (the Foundry connector).

WHAT: Exposes the ontology + datasets + read-only query execution as MCP tools,
      so ANY MCP client (our LangGraph agent, Claude Desktop, an IDE) can use
      Foundry data the same governed way. Run:  python -m app.mcp_server (stdio)

TOOLS (all read-only — there is intentionally NO write/mutation tool):
  list_ontology_objects()            get_ontology_object(object_type)
  traverse_links(from_object)        list_datasets()
  get_dataset_metadata(dataset_id)   execute_query(dataset_id, filters, role)
  execute_query returns rows + lineage metadata, and REFUSES out-of-scope roles.
      The role parameter demonstrates server-side access enforcement: the server
      never trusts the client to have checked.
"""
from __future__ import annotations
from datetime import datetime, timezone
from mcp.server.fastmcp import FastMCP
from .store import STORE

mcp = FastMCP("palantir-foundry-analyst")


@mcp.tool()
def list_ontology_objects() -> list[dict]:
    """List all Foundry Object Types in the sample ontology."""
    return STORE.list_objects()


@mcp.tool()
def get_ontology_object(object_type: str) -> dict:
    """Get one Object Type: properties, primary key, backing dataset."""
    obj = STORE.get_object(object_type)
    return obj or {"error": f"unknown object type: {object_type}"}


@mcp.tool()
def traverse_links(from_object: str) -> list[dict]:
    """Ontology traversal: which Links leave this object? (e.g. Supplier -> PurchaseOrder)"""
    return STORE.traverse_links(from_object)


@mcp.tool()
def list_datasets() -> list[dict]:
    """List datasets with owner, updated_at, access_roles, record_count."""
    return STORE.list_datasets()


@mcp.tool()
def get_dataset_metadata(dataset_id: str) -> dict:
    """Metadata for one dataset."""
    return STORE.get_dataset(dataset_id) or {"error": f"unknown dataset: {dataset_id}"}


@mcp.tool()
def execute_query(dataset_id: str, filters: dict | None = None, role: str = "analyst", limit: int = 50) -> dict:
    """READ-ONLY query. Refuses datasets outside the role's access scope (server-side)."""
    ds = STORE.get_dataset(dataset_id)
    if ds is None:
        return {"error": f"unknown dataset: {dataset_id}", "rows": []}
    if role not in ds["access_roles"]:
        return {"error": f"ACCESS DENIED: role '{role}' cannot read {dataset_id} "
                         f"(requires {ds['access_roles']})", "rows": []}
    rows = STORE.query(dataset_id, filters or {}, limit)
    return {
        "dataset_id": dataset_id, "object_type": ds["object_type"], "filters": filters or {},
        "row_count": len(rows), "rows": rows,
        "lineage": {"dataset_id": dataset_id, "object_type": ds["object_type"],
                    "source_owner": ds["owner"], "dataset_updated_at": ds["updated_at"],
                    "retrieved_at": datetime.now(timezone.utc).isoformat()},
    }


@mcp.resource("ontology://objects")
def ontology_resource() -> str:
    """Ontology as a readable MCP resource."""
    import json
    return json.dumps(STORE.ontology, indent=2)


def main():
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
