import re
from typing import Any

from backend.app.agent.state import AgentState
from backend.app.agent.tools import (
    BudgetItem,
    CalculateBudgetInput,
    CheckInventoryInput,
    ExportPlanInput,
    GenerateProcurementListInput,
    IngredientRequirement,
    NutritionCheckInput,
    NutritionDishInput,
    calculate_budget,
    check_inventory,
    export_plan,
    generate_procurement_list,
    nutrition_check,
    search_dishes,
)


DISH_REQUIREMENTS = {
    "Chicken Power Bowl": [
        {"ingredient_name": "chicken_breast", "quantity": 0.22, "unit": "kg"},
        {"ingredient_name": "lemon", "quantity": 0.25, "unit": "piece"},
    ],
    "Tomato Beef Pasta": [
        {"ingredient_name": "ground_beef", "quantity": 0.16, "unit": "kg"},
        {"ingredient_name": "pasta", "quantity": 0.12, "unit": "kg"},
    ],
    "Shrimp Avocado Salad": [
        {"ingredient_name": "shrimp", "quantity": 0.15, "unit": "kg"},
        {"ingredient_name": "avocado", "quantity": 0.5, "unit": "piece"},
    ],
    "Mushroom Tofu Rice": [
        {"ingredient_name": "tofu", "quantity": 0.2, "unit": "kg"},
        {"ingredient_name": "mushroom", "quantity": 0.12, "unit": "kg"},
    ],
    "Lemon Grilled Fish Set": [
        {"ingredient_name": "fish", "quantity": 0.22, "unit": "kg"},
        {"ingredient_name": "lemon", "quantity": 0.5, "unit": "piece"},
    ],
}


def _extract_int(patterns: list[str], text: str, default: int) -> int:
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            return int(match.group(1))
    return default


def _extract_float(patterns: list[str], text: str, default: float) -> float:
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            return float(match.group(1))
    return default


def _parse_restrictions(text: str) -> list[str]:
    restrictions = []
    normalized = text.lower()
    if "vegetarian" in normalized or "素食" in text:
        restrictions.append("vegetarian")
    if "shellfish" in normalized or "虾" in text or "甲壳" in text:
        restrictions.append("shellfish")
    if "gluten" in normalized or "麸质" in text:
        restrictions.append("gluten")
    if "fish" in normalized or "鱼" in text:
        restrictions.append("fish")
    return restrictions


def _parse_tags(text: str) -> list[str]:
    tags = []
    normalized = text.lower()
    if "high protein" in normalized or "high_protein" in normalized or "高蛋白" in text:
        tags.append("high_protein")
    if "low fat" in normalized or "low_fat" in normalized or "低脂" in text:
        tags.append("low_fat")
    if "vegetarian" in normalized or "素食" in text:
        tags.append("vegetarian")
    return tags


def parse_user_request(state: AgentState) -> AgentState:
    structured_request = state.get("request")
    if structured_request:
        people_count = int(structured_request.get("people_count", 10))
        days = int(structured_request.get("days", 1))
        budget = float(structured_request.get("budget", 500.0))
        dietary_restrictions = list(structured_request.get("dietary_restrictions", []))
        tags = list(structured_request.get("tags", []))
    else:
        user_goal = state.get("user_goal", "")
        people_count = _extract_int([r"(\d+)\s*人", r"(\d+)\s*(?:people|persons)"], user_goal, 10)
        days = _extract_int([r"(\d+)\s*天", r"(\d+)\s*(?:day|days)"], user_goal, 1)
        budget = _extract_float(
            [
                r"预算\s*(\d+(?:\.\d+)?)",
                r"budget\s*(\d+(?:\.\d+)?)",
                r"\$\s*(\d+(?:\.\d+)?)",
            ],
            user_goal,
            500.0,
        )
        dietary_restrictions = _parse_restrictions(user_goal)
        tags = _parse_tags(user_goal)

    parsed_request = {
        "people_count": people_count,
        "days": days,
        "budget": budget,
        "dietary_restrictions": dietary_restrictions,
        "tags": tags,
    }

    return {
        "parsed_request": parsed_request,
        "needs_human_review": False,
        "review_reason": [],
        "tool_results": [],
        "findings": [
            f"Parsed request: {people_count} people, {days} day(s), budget {budget:.2f}."
        ],
        "recommendations": [],
        "tasks": [],
        "errors": [],
    }


def plan_menu(state: AgentState) -> AgentState:
    request = state["parsed_request"]
    context = state.get("context", {})
    target_budget_per_dish = max(request["budget"] / request["people_count"], 1)
    search_attempts = [
        {
            "budget_per_dish": target_budget_per_dish,
            "dietary_restrictions": request["dietary_restrictions"],
            "tags": request["tags"],
            "max_results": 20,
            "dish_catalog": context.get("dishes"),
        },
        {
            "dietary_restrictions": request["dietary_restrictions"],
            "tags": request["tags"],
            "max_results": 20,
            "dish_catalog": context.get("dishes"),
        },
        {
            "dietary_restrictions": request["dietary_restrictions"],
            "max_results": 20,
            "dish_catalog": context.get("dishes"),
        },
        {
            "max_results": 20,
            "dish_catalog": context.get("dishes"),
        },
    ]
    dish_result = None
    dishes = []
    for attempt in search_attempts:
        dish_result = search_dishes(attempt)
        dishes = dish_result.dishes
        if dishes:
            break

    if not dishes:
        return {
            "errors": [*state.get("errors", []), "No dishes matched the request."],
            "menu_plan": {"days": []},
        }

    planned_days = []
    budget_items = []
    nutrition_items = []
    for day in range(1, request["days"] + 1):
        dish = dishes[(day - 1) % len(dishes)]
        planned_days.append(
            {
                "day": day,
                "dishes": [dish.name],
                "servings": request["people_count"],
            }
        )
        budget_items.append(BudgetItem(dish_name=dish.name, servings=request["people_count"]))
        nutrition_items.append(NutritionDishInput(dish_name=dish.name, servings=request["people_count"]))

    nutrition = nutrition_check(
        NutritionCheckInput(
            dishes=nutrition_items,
            people_count=request["people_count"],
            dish_catalog=context.get("dishes"),
        )
    )
    menu_plan = {
        "people_count": request["people_count"],
        "days": request["days"],
        "budget": request["budget"],
        "dietary_restrictions": request["dietary_restrictions"],
        "planned_days": planned_days,
        "nutrition": nutrition.model_dump(),
    }

    return {
        "menu_plan": menu_plan,
        "tool_results": [
            *state.get("tool_results", []),
            {"tool": "search_dishes", "result": dish_result.model_dump()},
            {"tool": "nutrition_check", "result": nutrition.model_dump()},
        ],
        "findings": [
            *state.get("findings", []),
            f"Generated a {request['days']}-day menu with {len(planned_days)} planned meal slot(s).",
        ],
    }


def check_budget(state: AgentState) -> AgentState:
    request = state["parsed_request"]
    menu_plan = state["menu_plan"]
    context = state.get("context", {})
    items = [
        BudgetItem(dish_name=dish_name, servings=day["servings"])
        for day in menu_plan.get("planned_days", [])
        for dish_name in day["dishes"]
    ]
    budget_result = calculate_budget(
        CalculateBudgetInput(
            items=items,
            people_count=request["people_count"],
            dish_catalog=context.get("dishes"),
        )
    )
    budget_exceeded = budget_result.total_price > request["budget"]
    finding = (
        f"Budget check: total {budget_result.total_price:.2f}, "
        f"per person {budget_result.price_per_person:.2f}, limit {request['budget']:.2f}."
    )

    return {
        "budget_result": budget_result.model_dump(),
        "budget_exceeded": budget_exceeded,
        "tool_results": [
            *state.get("tool_results", []),
            {"tool": "calculate_budget", "result": budget_result.model_dump()},
        ],
        "findings": [*state.get("findings", []), finding],
    }


def check_menu_inventory(state: AgentState) -> AgentState:
    context = state.get("context", {})
    requirements_by_key: dict[tuple[str, str], float] = {}
    for day in state.get("menu_plan", {}).get("planned_days", []):
        for dish_name in day["dishes"]:
            for requirement in DISH_REQUIREMENTS.get(dish_name, []):
                key = (requirement["ingredient_name"], requirement["unit"])
                requirements_by_key[key] = requirements_by_key.get(key, 0.0) + (
                    requirement["quantity"] * day["servings"]
                )

    requirements = [
        IngredientRequirement(ingredient_name=name, quantity=round(quantity, 2), unit=unit)
        for (name, unit), quantity in requirements_by_key.items()
    ]
    inventory_result = check_inventory(
        CheckInventoryInput(requirements=requirements, inventory_items=context.get("inventory_items"))
    )
    finding = (
        "Inventory check: all required ingredients are sufficient."
        if inventory_result.is_sufficient
        else f"Inventory check: {len(inventory_result.shortages)} ingredient(s) need procurement."
    )

    return {
        "inventory_requirements": [item.model_dump() for item in requirements],
        "inventory_result": inventory_result.model_dump(),
        "tool_results": [
            *state.get("tool_results", []),
            {"tool": "check_inventory", "result": inventory_result.model_dump()},
        ],
        "findings": [*state.get("findings", []), finding],
    }


def generate_procurement(state: AgentState) -> AgentState:
    context = state.get("context", {})
    shortages = [
        IngredientRequirement(
            ingredient_name=item["ingredient_name"],
            quantity=item["shortage_quantity"],
            unit=item["unit"],
        )
        for item in state.get("inventory_result", {}).get("shortages", [])
        if item["shortage_quantity"] > 0
    ]
    procurement_result = generate_procurement_list(
        GenerateProcurementListInput(
            shortages=shortages,
            inventory_items=context.get("inventory_items"),
            supplier_quotes=context.get("supplier_quotes"),
        )
    )
    finding = (
        "Procurement list is empty."
        if not procurement_result.items
        else f"Generated procurement list with {len(procurement_result.items)} item(s), total {procurement_result.total_price:.2f}."
    )

    return {
        "procurement_result": procurement_result.model_dump(),
        "tool_results": [
            *state.get("tool_results", []),
            {"tool": "generate_procurement_list", "result": procurement_result.model_dump()},
        ],
        "findings": [*state.get("findings", []), finding],
    }


def human_review(state: AgentState) -> AgentState:
    reasons = []
    if state.get("budget_exceeded"):
        reasons.append("Budget exceeded")
    if not state.get("inventory_result", {}).get("is_sufficient", True):
        reasons.append("Inventory shortage")

    recommendations = [*state.get("recommendations", [])]
    recommendations.append(
        {
            "type": "human_review",
            "title": "Manual review required",
            "reason": "; ".join(reasons),
            "confidence": 1.0,
        }
    )

    return {
        "needs_human_review": True,
        "review_reason": reasons,
        "recommendations": recommendations,
        "tasks": [*state.get("tasks", []), "Review budget and procurement list before execution."],
        "findings": [*state.get("findings", []), f"Human review required: {', '.join(reasons)}."],
    }


def finalize_plan(state: AgentState) -> AgentState:
    procurement_items = state.get("procurement_result", {}).get("items", [])
    exported = export_plan(
        ExportPlanInput(
            menu_plan=state.get("menu_plan", {}),
            procurement_list=procurement_items,
            format="markdown",
        )
    )
    recommendations = [*state.get("recommendations", [])]
    if not state.get("needs_human_review", False):
        recommendations.append(
            {
                "type": "menu_plan",
                "title": "Menu plan ready for execution",
                "reason": "Budget and inventory checks passed without manual review.",
                "confidence": 0.84,
            }
        )

    tasks = [*state.get("tasks", [])]
    if procurement_items:
        tasks.append("Create procurement order from generated shortage list.")
    tasks.append("Confirm final menu plan with kitchen team.")

    final_output = {
        "status": "pending_review" if state.get("needs_human_review") else "ready",
        "menu_plan": state.get("menu_plan", {}),
        "budget_result": state.get("budget_result", {}),
        "inventory_result": state.get("inventory_result", {}),
        "procurement_result": state.get("procurement_result", {}),
        "review_reason": state.get("review_reason", []),
    }

    return {
        "final_output": final_output,
        "exported_plan": exported.content,
        "recommendations": recommendations,
        "tasks": tasks,
        "tool_results": [
            *state.get("tool_results", []),
            {"tool": "export_plan", "result": exported.model_dump()},
        ],
        "findings": [*state.get("findings", []), f"Final plan status: {final_output['status']}."],
    }


def should_human_review(state: AgentState) -> str:
    if state.get("budget_exceeded") or not state.get("inventory_result", {}).get("is_sufficient", True):
        return "human_review"
    return "finalize_plan"
