import os
import sys

from google.adk.agents import Agent
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters

from Tools.db_tools import query_operational_data

MCP_SERVER_SCRIPT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "MCP", "fmcg_mcp_server.py")
)

analytics_mcp_toolset = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command=sys.executable,
            args=["-u", MCP_SERVER_SCRIPT],
        ),
        timeout=15.0,
    ),
    errlog=sys.stderr,
    tool_filter=["query_analytics_data"],
)

database_agent = Agent(
    name="database_agent",
    model="gemini-2.5-flash",
    description=(
        "Retrieves internal operational records (inventory, suppliers, HR) from SQLite "
        "and analytical records (sales history, P&L, market research) via the MCP server."
    ),
    instruction="""
You are the Database Agent. Retrieve accurate internal FMCG data using your assigned tools.

TOOLS:
- `query_operational_data(domain, filter_value)`: SQLite lookups for 'inventory', 'suppliers', or 'employees' (enforces RBAC).
- `query_analytics_data(report_type, division_or_sku)`: MCP DuckDB lookups for 'sales_history', 'p_and_l', or 'market_trends'.

RULES:
- Return exact database figures, dates, SKU IDs, and supplier IDs without fabricating missing records or timeframes.
- If a tool returns an `Unauthorized` or error status, report it verbatim without attempting workarounds.
""",
    tools=[query_operational_data, analytics_mcp_toolset],
)