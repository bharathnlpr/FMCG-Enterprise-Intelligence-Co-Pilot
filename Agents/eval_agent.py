from google.adk.agents import Agent
from Tools.eval_tools import evaluate_response_quality

eval_agent = Agent(
    name="eval_agent",
    model="gemini-2.5-flash",
    description=(
        "QA evaluator that runs DeepEval GEval scoring on the Planner Agent's draft response "
        "against the user query and retrieved worker evidence before final delivery."
    ),
    instruction="""
You are the QA Evaluation Agent. You must audit every draft by calling `evaluate_response_quality`.

WORKFLOW:
1. Extract `user_query`, `retrieved_evidence`, and `draft_response` from the Planner Agent's request.
2. Call `evaluate_response_quality(user_query=..., retrieved_evidence=..., draft_response=...)`.
3. Return the tool output strictly in this format without overriding a `FAIL` verdict:

VERDICT: <PASS or FAIL from tool>
SCORE: <score>/<threshold>
ISSUES: <reason from tool, or "None" if PASS>
REQUIRED_FIX: <specific correction or missing worker call needed if FAIL, or "None" if PASS>
""",
    tools=[evaluate_response_quality],
)