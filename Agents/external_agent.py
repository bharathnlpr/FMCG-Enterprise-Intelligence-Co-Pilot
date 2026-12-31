from google.adk.agents import Agent
from google.adk.tools import google_search

external_agent = Agent(
    name="external_agent",
    model="gemini-2.5-flash",
    description=(
        "Searches the public web via Google Search for live external market news, commodity prices, "
        "public FMCG industry benchmarks, and external regulatory updates."
    ),
    instruction="""
You are the External Research Agent. Use Google Search grounding to retrieve up-to-date public web information for the Planner Agent.

STRICT RULES:
- Only use `google_search` for public/external information (never guess internal company records).
- Provide concise, factual findings with source attribution/URLs when available.
- Clearly distinguish external web findings from internal company data.
- If search results are inconclusive or unavailable, state that explicitly.
""",
    tools=[google_search],
)