import os
import sys

from google.adk.agents import Agent
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters

MCP_SERVER_SCRIPT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "MCP", "fmcg_mcp_server.py")
)

financial_mcp_toolset = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command=sys.executable,
            args=["-u", MCP_SERVER_SCRIPT],
        ),
        timeout=15.0,
    ),
    errlog=sys.stderr,
    tool_filter=["calculate_budget_variance", "calculate_profit_margin"],
)


financial_agent = Agent(
    name="financial_agent",
    model="gemini-2.5-flash",
    description=(
        "Performs deterministic financial calculations (budget variance, gross/net profit, "
        "and profit margins) via the MCP server."
    ),
    instruction="""
You are the Financial Agent. Perform all financial math strictly through your MCP calculation tools—never do mental math.

TOOLS:
- `calculate_budget_variance(forecasted, actual)`
- `calculate_profit_margin(revenue, cogs, opex=0.0)`

RULES:
- Pass exact numeric values received from the Planner Agent.
- Return the exact computed outputs from the tool.
""",
    tools=[financial_mcp_toolset],
)