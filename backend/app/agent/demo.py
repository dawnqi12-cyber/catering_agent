from backend.app.agent.graph import restaurant_ops_graph


def main() -> None:
    print("RestaurantOps Agent CLI Demo")
    print("Example: Plan 1 day menu for 4 people, budget 160, high protein")
    user_goal = input("Enter catering requirement: ").strip()
    if not user_goal:
        user_goal = "Plan 1 day menu for 4 people, budget 160, high protein"

    result = restaurant_ops_graph.invoke({"store_id": 1, "user_goal": user_goal})

    print("\nStatus:", result.get("final_output", {}).get("status"))
    print("\nFindings:")
    for finding in result.get("findings", []):
        print(f"- {finding}")

    print("\nRecommendations:")
    for recommendation in result.get("recommendations", []):
        print(f"- {recommendation['title']}: {recommendation['reason']}")

    print("\nTasks:")
    for task in result.get("tasks", []):
        print(f"- {task}")

    print("\nExported Plan:\n")
    print(result.get("exported_plan", ""))


if __name__ == "__main__":
    main()
