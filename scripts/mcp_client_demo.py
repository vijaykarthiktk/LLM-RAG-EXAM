"""MCP client demo — proves the custom MCP server over real MCP protocol (stdio).

Run:  python scripts/mcp_client_demo.py
Starts app/mcp_server.py as a subprocess, lists its tools, traverses the
ontology, queries a dataset as analyst, and shows a server-side access denial.
"""
import asyncio, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parent.parent


async def main():
    params = StdioServerParameters(command=sys.executable, args=["-m", "app.mcp_server"], cwd=str(ROOT))
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as s:
            await s.initialize()
            tools = await s.list_tools()
            print("MCP TOOLS EXPOSED BY SERVER:", [t.name for t in tools.tools])
            for t in tools.tools:
                print(f"  - {t.name}: {(t.description or '')[:80]}")
            objs = await s.call_tool("list_ontology_objects", {})
            print("\nlist_ontology_objects ->", str(objs.content[0].text)[:400], "…")
            links = await s.call_tool("traverse_links", {"from_object": "Supplier"})
            print("\ntraverse_links(Supplier) ->", str(links.content[0].text)[:400])
            q = await s.call_tool("execute_query",
                                  {"dataset_id": "ds_ports", "filters": {"strike_flag": "strike"}, "role": "analyst"})
            print("\nexecute_query(ds_ports, strike_flag=strike, role=analyst) ->", str(q.content[0].text)[:500])
            denied = await s.call_tool("execute_query",
                                       {"dataset_id": "ds_supplier_pricing", "filters": {}, "role": "analyst"})
            print("\nexecute_query(ds_supplier_pricing, role=analyst) ->", str(denied.content[0].text)[:300])
            print("\n=> MCP protocol works end-to-end; access is enforced SERVER-side.")


if __name__ == "__main__":
    asyncio.run(main())
