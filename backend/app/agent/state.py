from typing import Any, TypedDict


class RecommendationState(TypedDict, total=False):
    type: str
    title: str
    reason: str
    confidence: float


class AgentState(TypedDict, total=False):
    store_id: int
    user_goal: str
    request: dict[str, Any]
    context: dict[str, Any]
    parsed_request: dict[str, Any]
    menu_plan: dict[str, Any]
    budget_result: dict[str, Any]
    budget_exceeded: bool
    inventory_requirements: list[dict[str, Any]]
    inventory_result: dict[str, Any]
    procurement_result: dict[str, Any]
    needs_human_review: bool
    review_reason: list[str]
    final_output: dict[str, Any]
    exported_plan: str
    tool_results: list[dict[str, Any]]
    findings: list[str]
    recommendations: list[RecommendationState]
    tasks: list[str]
    errors: list[str]
