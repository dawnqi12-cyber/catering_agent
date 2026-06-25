import json

from backend.app.agent.tools import (
    CalculateBudgetInput,
    CheckInventoryInput,
    ExportPlanInput,
    GenerateProcurementListInput,
    IngredientRequirement,
    NutritionCheckInput,
    NutritionDishInput,
    SearchDishesInput,
    BudgetItem,
    calculate_budget,
    check_inventory,
    export_plan,
    generate_procurement_list,
    nutrition_check,
    search_dishes,
)


def test_search_dishes_filters_by_budget_tag_and_restriction():
    result = search_dishes(
        SearchDishesInput(
            budget_per_dish=40,
            tags=["high_protein"],
            dietary_restrictions=["shellfish"],
        )
    )

    assert result.total_count == 1
    assert result.dishes[0].name == "Chicken Power Bowl"


def test_calculate_budget_returns_total_and_per_person_price():
    result = calculate_budget(
        CalculateBudgetInput(
            people_count=4,
            items=[
                BudgetItem(dish_name="Chicken Power Bowl", servings=2),
                BudgetItem(dish_name="Mushroom Tofu Rice", servings=2),
            ],
        )
    )

    assert result.total_price == 120.0
    assert result.price_per_person == 30.0
    assert len(result.lines) == 2


def test_check_inventory_detects_shortages():
    result = check_inventory(
        CheckInventoryInput(
            requirements=[
                IngredientRequirement(ingredient_name="chicken_breast", quantity=10, unit="kg"),
                IngredientRequirement(ingredient_name="shrimp", quantity=8, unit="kg"),
            ]
        )
    )

    assert result.is_sufficient is False
    assert len(result.shortages) == 1
    assert result.shortages[0].ingredient_name == "shrimp"
    assert result.shortages[0].shortage_quantity == 2


def test_generate_procurement_list_uses_supplier_quote():
    result = generate_procurement_list(
        GenerateProcurementListInput(
            shortages=[
                IngredientRequirement(ingredient_name="shrimp", quantity=2, unit="kg"),
                IngredientRequirement(ingredient_name="lemon", quantity=10, unit="piece"),
            ]
        )
    )

    assert result.total_price == 156.0
    assert result.items[0].supplier == "Harbor Seafood"
    assert result.items[1].supplier == "Daily Produce"


def test_nutrition_check_marks_reasonable_menu_as_balanced():
    result = nutrition_check(
        NutritionCheckInput(
            people_count=2,
            dishes=[
                NutritionDishInput(dish_name="Chicken Power Bowl", servings=1),
                NutritionDishInput(dish_name="Mushroom Tofu Rice", servings=1),
            ],
        )
    )

    assert result.is_balanced is True
    assert result.calories_per_person == 540.0
    assert result.protein_per_person == 32.0


def test_export_plan_supports_markdown_and_json():
    markdown = export_plan(
        ExportPlanInput(
            format="markdown",
            menu_plan={"people_count": 4, "days": 1, "dishes": ["Chicken Power Bowl"]},
            procurement_list=[
                {
                    "ingredient_name": "chicken_breast",
                    "quantity": 2,
                    "unit": "kg",
                    "supplier": "Green Fresh",
                    "subtotal": 47.0,
                }
            ],
        )
    )
    json_export = export_plan(
        {
            "format": "json",
            "menu_plan": {"people_count": 4},
            "procurement_list": [],
        }
    )

    assert markdown.file_extension == ".md"
    assert "# Catering Menu Plan" in markdown.content
    assert json.loads(json_export.content)["menu_plan"]["people_count"] == 4
