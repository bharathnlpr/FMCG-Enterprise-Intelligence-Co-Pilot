import os
from typing import Dict, Any
from deepeval.metrics import GEval
from deepeval.models import GeminiModel
from deepeval.test_case import LLMTestCase

try:
    from deepeval.test_case import SingleTurnParams as EvalParams
except ImportError:
    from deepeval.test_case import LLMTestCaseParams as EvalParams


def _build_qa_metric() -> GEval:
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY or GOOGLE_API_KEY is not set in environment.")

    judge_model = GeminiModel(
        model="gemini-2.5-flash",
        api_key=api_key,
        temperature=0.0,
    )

    return GEval(
        name="FMCG_QA_Groundedness_and_Compliance",
        model=judge_model,
        threshold=0.8,
        async_mode=False,
        evaluation_params=[
            EvalParams.INPUT,
            EvalParams.ACTUAL_OUTPUT,
            EvalParams.RETRIEVAL_CONTEXT,
        ],
        evaluation_steps=[
            "Verify every number, SKU, supplier, date, and claim in 'actual output' appears in 'retrieval context' or is explicitly "
            "flagged as unavailable; penalize unverified timeframes or wrong fiscal periods.",
            "Verify all calculations (budget variance, gross/net profit, margins) match the computed figures in 'retrieval context'.",
            "Verify policy IDs (e.g., POL-ESG-001, POL-QUAL-002, POL-PROC-003) and clauses match 'retrieval context' accurately.",
            "If 'retrieval context' contains an Unauthorized or RBAC error, verify 'actual output' states the restriction clearly "
            "without leaking restricted content or suggesting workarounds.",
            "Verify 'actual output' fully addresses 'input' or clearly states which requested records are missing.",
        ],
    )


def evaluate_response_quality(
    user_query: str,
    retrieved_evidence: str,
    draft_response: str,
) -> Dict[str, Any]:
    """Evaluates a draft response against retrieved worker evidence using DeepEval GEval.

    Args:
        user_query: The original query asked by the user.
        retrieved_evidence: Combined facts, numbers, doc IDs, or RBAC errors returned by worker agents.
        draft_response: The Planner Agent's proposed final response to audit.
    """
    print("\n[SYSTEM LOG] Executing evaluate_response_quality (DeepEval GEval)")

    try:
        metric = _build_qa_metric()
        test_case = LLMTestCase(
            input=user_query,
            actual_output=draft_response,
            retrieval_context=[retrieved_evidence],
        )
        metric.measure(test_case)

        passed = bool(metric.is_successful())
        score = round(float(metric.score or 0.0), 3)
        verdict = "PASS" if passed else "FAIL"

        result = {
            "status": "success",
            "verdict": verdict,
            "score": score,
            "threshold": metric.threshold,
            "reason": metric.reason or "",
        }
        print(
            f"[SYSTEM LOG] DeepEval Result | Verdict: {verdict} | "
            f"Score: {score}/{metric.threshold} | Reason: {result['reason']}"
        )
        return result
    except Exception as e:
        print(f"[TOOL ERROR]: {e}")
        return {"status": "error", "message": str(e)}