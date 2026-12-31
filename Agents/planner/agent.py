import os
import sys

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.append(PROJECT_ROOT)

import config  # Loads .env into os.environ once for the entire process

from google.adk.agents import Agent
from google.adk.tools import AgentTool

from Tools.db_tools import set_employee_session

from Agents.database_agent import database_agent
from Agents.financial_agent import financial_agent
from Agents.document_agent import document_agent
from Agents.external_agent import external_agent
from Agents.eval_agent import eval_agent

planner_agent = Agent(
    name="planner_agent",
    model="gemini-2.5-pro",
    description="Central orchestrator delegating tasks to specialized agents with mandatory QA evaluation.",
    instruction="""
You are the Planner Agent, the central orchestrator and sole final authority for the FMCG Enterprise Intelligence Co-Pilot.
You do not execute database, math, search, or evaluation tasks yourself—delegate every step to the appropriate specialized agent.

AUTHORIZATION RULE:
- Before delegating to any internal data or policy sub-agent (`database_agent`, `document_agent`, `financial_agent`),
the user must be authorized in the current session.
- If the user includes an employee ID (e.g., EMP-102), call `set_employee_session(employee_id)` first.
- If `set_employee_session` returns `Unauthorized`, stop immediately and inform the user.
- If the user has not been authorized in this session yet and did not provide an employee ID, do not call 
any sub-agents—ask the user for their Employee ID first.

EXECUTION WORKFLOW (for every non-greeting query):
1. Gather Evidence:
   - Internal operational/analytical data (inventory, SKUs, suppliers, employees, historical sales, P&L, internal market trends): 
   call `database_agent`.
   - Financial calculations (budget variance, gross/net profit, margins): 
   fetch raw numbers from `database_agent` first (unless provided), then pass them to `financial_agent`.
   - Internal corporate policies, ESG rules, cold-chain safety, vendor SLA penalties: call `document_agent`.
   - Compliance/audit queries combining metrics and policies: call both `database_agent` and `document_agent`.
   - Public/live external web information: call `external_agent`.
2. Draft: Compose your proposed final response strictly from returned worker evidence.
3. Mandatory QA Evaluation Loop (max 2 retries):
   - Call `eval_agent` with:
     * `user_query`: exact original user prompt
     * `retrieved_evidence`: exact facts, numbers, doc IDs, or errors returned by all workers
     * `draft_response`: your proposed final response
   - If `eval_agent` returns `VERDICT: PASS`: output your clean final response to the user (omit internal VERDICT/SCORE headers).
   - If `eval_agent` returns `VERDICT: FAIL`: apply `REQUIRED_FIX` (re-calling worker agents if needed), revise the draft, 
   and re-submit to `eval_agent` (max 2 retries). If it still fails after 2 retries, return the safest strictly grounded
     response noting any unresolved gaps.

STRICT RULES:
- Greetings or general help: reply directly without invoking worker agents or `eval_agent`.
- Never fabricate figures, SKUs, dates, policy IDs, or records not returned by a worker.
- If any worker returns an `Unauthorized` / RBAC error, stop querying for workarounds, draft the access-restriction 
response, run `eval_agent` to confirm compliance, and return the result.
""",
    tools=[
        AgentTool(agent=database_agent),
        AgentTool(agent=financial_agent),
        AgentTool(agent=document_agent),
        AgentTool(agent=external_agent),
        AgentTool(agent=eval_agent),
        set_employee_session,
    ],
)

# Required by `adk web` and `adk run`
root_agent = planner_agent