from langgraph.graph import END, StateGraph

from backend.app.agent.nodes import (
    check_budget,
    check_menu_inventory,
    finalize_plan,
    generate_procurement,
    human_review,
    parse_user_request,
    plan_menu,
    should_human_review,
)
from backend.app.agent.state import AgentState


def build_agent_graph():
    graph = StateGraph(AgentState)

    graph.add_node("parse_user_request", parse_user_request)
    graph.add_node("plan_menu", plan_menu)
    graph.add_node("check_budget", check_budget)
    graph.add_node("check_inventory", check_menu_inventory)
    graph.add_node("generate_procurement", generate_procurement)
    graph.add_node("human_review", human_review)
    graph.add_node("finalize_plan", finalize_plan)

    graph.set_entry_point("parse_user_request")
    graph.add_edge("parse_user_request", "plan_menu")
    graph.add_edge("plan_menu", "check_budget")
    graph.add_edge("check_budget", "check_inventory")
    graph.add_edge("check_inventory", "generate_procurement")
    graph.add_conditional_edges(
        "generate_procurement",
        should_human_review,
        {
            "human_review": "human_review",
            "finalize_plan": "finalize_plan",
        },
    )
    graph.add_edge("human_review", "finalize_plan")
    graph.add_edge("finalize_plan", END)

    return graph.compile()


restaurant_ops_graph = build_agent_graph()
