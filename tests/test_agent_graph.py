from backend.app.agent.graph import restaurant_ops_graph


def test_agent_graph_generates_ready_plan_without_review():
    result = restaurant_ops_graph.invoke(
        {
            "store_id": 1,
            "user_goal": "Plan 1 day menu for 4 people, budget 160, high protein",
        }
    )

    assert result["final_output"]["status"] == "ready"
    assert result["budget_exceeded"] is False
    assert result["inventory_result"]["is_sufficient"] is True
    assert result["needs_human_review"] is not True
    assert result["findings"]
    assert result["recommendations"]
    assert result["tasks"]
    assert "# Catering Menu Plan" in result["exported_plan"]


def test_agent_graph_routes_budget_overrun_to_human_review():
    result = restaurant_ops_graph.invoke(
        {
            "store_id": 1,
            "user_goal": "Plan 1 day menu for 4 people, budget 50, high protein",
        }
    )

    assert result["final_output"]["status"] == "pending_review"
    assert result["budget_exceeded"] is True
    assert result["needs_human_review"] is True
    assert "Budget exceeded" in result["review_reason"]
    assert any(item["type"] == "human_review" for item in result["recommendations"])


def test_agent_graph_accepts_structured_request_and_context():
    result = restaurant_ops_graph.invoke(
        {
            "store_id": 1,
            "request": {
                "people_count": 2,
                "days": 1,
                "budget": 80,
                "dietary_restrictions": [],
                "tags": ["high_protein"],
            },
            "context": {
                "dishes": [
                    {
                        "name": "Chicken Power Bowl",
                        "category": "fitness",
                        "price": 32.0,
                        "calories": 520,
                        "protein": 42.0,
                        "tags": ["high_protein"],
                        "allergens": [],
                    }
                ],
                "inventory_items": [
                    {
                        "name": "chicken_breast",
                        "unit": "kg",
                        "stock_quantity": 1.0,
                        "unit_price": 24.0,
                    },
                    {
                        "name": "lemon",
                        "unit": "piece",
                        "stock_quantity": 2.0,
                        "unit_price": 1.8,
                    },
                ],
                "supplier_quotes": [],
            },
        }
    )

    assert result["parsed_request"]["people_count"] == 2
    assert result["inventory_result"]["lines"]
    assert result["final_output"]["status"] == "ready"
