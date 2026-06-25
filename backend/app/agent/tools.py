import json
from typing import Any, Literal

from pydantic import BaseModel, Field


LOCAL_DISHES = [
    {
        "name": "Chicken Power Bowl",
        "category": "fitness",
        "price": 32.0,
        "calories": 520,
        "protein": 42.0,
        "tags": ["high_protein", "low_fat", "lunch"],
        "allergens": [],
    },
    {
        "name": "Tomato Beef Pasta",
        "category": "main",
        "price": 38.0,
        "calories": 680,
        "protein": 31.0,
        "tags": ["popular", "high_energy"],
        "allergens": ["gluten"],
    },
    {
        "name": "Shrimp Avocado Salad",
        "category": "salad",
        "price": 45.0,
        "calories": 430,
        "protein": 26.0,
        "tags": ["low_carb", "high_protein"],
        "allergens": ["shellfish"],
    },
    {
        "name": "Mushroom Tofu Rice",
        "category": "vegetarian",
        "price": 28.0,
        "calories": 560,
        "protein": 22.0,
        "tags": ["vegetarian", "high_fiber"],
        "allergens": ["soy"],
    },
    {
        "name": "Lemon Grilled Fish Set",
        "category": "set",
        "price": 49.0,
        "calories": 610,
        "protein": 45.0,
        "tags": ["high_protein", "dinner"],
        "allergens": ["fish"],
    },
]

LOCAL_INVENTORY = [
    {"name": "chicken_breast", "unit": "kg", "stock_quantity": 18.0, "unit_price": 24.0},
    {"name": "ground_beef", "unit": "kg", "stock_quantity": 10.0, "unit_price": 58.0},
    {"name": "pasta", "unit": "kg", "stock_quantity": 16.0, "unit_price": 12.0},
    {"name": "shrimp", "unit": "kg", "stock_quantity": 6.0, "unit_price": 72.0},
    {"name": "avocado", "unit": "piece", "stock_quantity": 35.0, "unit_price": 7.5},
    {"name": "tofu", "unit": "kg", "stock_quantity": 20.0, "unit_price": 8.0},
    {"name": "mushroom", "unit": "kg", "stock_quantity": 12.0, "unit_price": 18.0},
    {"name": "fish", "unit": "kg", "stock_quantity": 8.0, "unit_price": 46.0},
    {"name": "lemon", "unit": "piece", "stock_quantity": 40.0, "unit_price": 1.8},
]

LOCAL_SUPPLIER_QUOTES = [
    {"supplier": "Green Fresh", "ingredient": "chicken_breast", "quote_price": 23.5},
    {"supplier": "Green Fresh", "ingredient": "ground_beef", "quote_price": 57.0},
    {"supplier": "City Grain", "ingredient": "pasta", "quote_price": 11.5},
    {"supplier": "Harbor Seafood", "ingredient": "shrimp", "quote_price": 70.0},
    {"supplier": "Harbor Seafood", "ingredient": "fish", "quote_price": 45.0},
    {"supplier": "Daily Produce", "ingredient": "avocado", "quote_price": 7.2},
    {"supplier": "Daily Produce", "ingredient": "lemon", "quote_price": 1.6},
    {"supplier": "Local Market", "ingredient": "tofu", "quote_price": 7.8},
    {"supplier": "Local Market", "ingredient": "mushroom", "quote_price": 17.5},
]


class DishOption(BaseModel):
    name: str
    category: str
    price: float
    calories: int
    protein: float
    tags: list[str] = Field(default_factory=list)
    allergens: list[str] = Field(default_factory=list)


class SearchDishesInput(BaseModel):
    budget_per_dish: float | None = Field(default=None, gt=0)
    dietary_restrictions: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    max_results: int = Field(default=10, ge=1, le=50)
    dish_catalog: list[dict[str, Any]] | None = None


class SearchDishesOutput(BaseModel):
    dishes: list[DishOption]
    total_count: int
    applied_filters: dict[str, Any]


class BudgetItem(BaseModel):
    dish_name: str
    servings: int = Field(default=1, ge=1)
    unit_price: float | None = Field(default=None, gt=0)


class BudgetLine(BaseModel):
    dish_name: str
    servings: int
    unit_price: float
    subtotal: float


class CalculateBudgetInput(BaseModel):
    items: list[BudgetItem]
    people_count: int = Field(ge=1)
    dish_catalog: list[dict[str, Any]] | None = None


class CalculateBudgetOutput(BaseModel):
    total_price: float
    price_per_person: float
    lines: list[BudgetLine]


class IngredientRequirement(BaseModel):
    ingredient_name: str
    quantity: float = Field(gt=0)
    unit: str


class InventoryCheckLine(BaseModel):
    ingredient_name: str
    required_quantity: float
    stock_quantity: float
    shortage_quantity: float
    unit: str
    is_enough: bool


class CheckInventoryInput(BaseModel):
    requirements: list[IngredientRequirement]
    inventory_items: list[dict[str, Any]] | None = None


class CheckInventoryOutput(BaseModel):
    is_sufficient: bool
    lines: list[InventoryCheckLine]
    shortages: list[InventoryCheckLine]


class ProcurementItem(BaseModel):
    ingredient_name: str
    quantity: float
    unit: str
    supplier: str
    unit_price: float
    subtotal: float


class GenerateProcurementListInput(BaseModel):
    shortages: list[IngredientRequirement]
    prefer_lowest_quote: bool = True
    inventory_items: list[dict[str, Any]] | None = None
    supplier_quotes: list[dict[str, Any]] | None = None


class GenerateProcurementListOutput(BaseModel):
    items: list[ProcurementItem]
    total_price: float


class NutritionDishInput(BaseModel):
    dish_name: str
    servings: int = Field(default=1, ge=1)


class NutritionCheckInput(BaseModel):
    dishes: list[NutritionDishInput]
    people_count: int = Field(ge=1)
    dish_catalog: list[dict[str, Any]] | None = None


class NutritionCheckOutput(BaseModel):
    total_calories: int
    total_protein: float
    calories_per_person: float
    protein_per_person: float
    is_balanced: bool
    warnings: list[str]


class ExportPlanInput(BaseModel):
    menu_plan: dict[str, Any]
    procurement_list: list[dict[str, Any]] = Field(default_factory=list)
    format: Literal["markdown", "json"] = "markdown"


class ExportPlanOutput(BaseModel):
    format: Literal["markdown", "json"]
    content: str
    file_extension: str


def _dish_by_name(name: str, dish_catalog: list[dict[str, Any]] | None = None) -> dict[str, Any] | None:
    dishes = dish_catalog or LOCAL_DISHES
    return next((dish for dish in dishes if dish["name"] == name), None)


def _inventory_by_name(
    name: str,
    inventory_items: list[dict[str, Any]] | None = None,
) -> dict[str, Any] | None:
    inventory = inventory_items or LOCAL_INVENTORY
    return next((item for item in inventory if item["name"] == name), None)


def _matches_restrictions(dish: dict[str, Any], restrictions: list[str]) -> bool:
    normalized = {item.lower() for item in restrictions}
    if not normalized:
        return True
    if "vegetarian" in normalized and "vegetarian" not in dish["tags"]:
        return False
    blocked_terms = normalized.intersection({dish["category"].lower(), dish["name"].lower()})
    blocked_allergens = normalized.intersection({allergen.lower() for allergen in dish["allergens"]})
    return not blocked_terms and not blocked_allergens


def search_dishes(params: SearchDishesInput | dict[str, Any]) -> SearchDishesOutput:
    payload = params if isinstance(params, SearchDishesInput) else SearchDishesInput.model_validate(params)
    required_tags = set(payload.tags)
    dishes = payload.dish_catalog or LOCAL_DISHES
    candidates = []

    for dish in dishes:
        if payload.budget_per_dish is not None and dish["price"] > payload.budget_per_dish:
            continue
        if required_tags and not required_tags.issubset(set(dish["tags"])):
            continue
        if not _matches_restrictions(dish, payload.dietary_restrictions):
            continue
        candidates.append(DishOption.model_validate(dish))

    return SearchDishesOutput(
        dishes=candidates[: payload.max_results],
        total_count=len(candidates),
        applied_filters=payload.model_dump(),
    )


def calculate_budget(params: CalculateBudgetInput | dict[str, Any]) -> CalculateBudgetOutput:
    payload = params if isinstance(params, CalculateBudgetInput) else CalculateBudgetInput.model_validate(params)
    lines = []

    for item in payload.items:
        dish = _dish_by_name(item.dish_name, payload.dish_catalog)
        if item.unit_price is None and dish is None:
            raise ValueError(f"Unknown dish and no unit_price provided: {item.dish_name}")
        unit_price = item.unit_price if item.unit_price is not None else float(dish["price"])
        subtotal = round(unit_price * item.servings, 2)
        lines.append(
            BudgetLine(
                dish_name=item.dish_name,
                servings=item.servings,
                unit_price=unit_price,
                subtotal=subtotal,
            )
        )

    total_price = round(sum(line.subtotal for line in lines), 2)
    return CalculateBudgetOutput(
        total_price=total_price,
        price_per_person=round(total_price / payload.people_count, 2),
        lines=lines,
    )


def check_inventory(params: CheckInventoryInput | dict[str, Any]) -> CheckInventoryOutput | dict[str, Any]:
    if isinstance(params, dict) and "requirements" not in params:
        return {
            "tool": "inventory_check",
            "findings": ["chicken_breast, lemon and packaging should be reviewed before tomorrow."],
        }

    payload = params if isinstance(params, CheckInventoryInput) else CheckInventoryInput.model_validate(params)
    lines = []
    for requirement in payload.requirements:
        inventory = _inventory_by_name(requirement.ingredient_name, payload.inventory_items)
        stock_quantity = float(inventory["stock_quantity"]) if inventory else 0.0
        shortage_quantity = max(round(requirement.quantity - stock_quantity, 2), 0.0)
        lines.append(
            InventoryCheckLine(
                ingredient_name=requirement.ingredient_name,
                required_quantity=requirement.quantity,
                stock_quantity=stock_quantity,
                shortage_quantity=shortage_quantity,
                unit=requirement.unit,
                is_enough=shortage_quantity == 0,
            )
        )

    shortages = [line for line in lines if not line.is_enough]
    return CheckInventoryOutput(
        is_sufficient=not shortages,
        lines=lines,
        shortages=shortages,
    )


def generate_procurement_list(
    params: GenerateProcurementListInput | dict[str, Any],
) -> GenerateProcurementListOutput:
    payload = (
        params
        if isinstance(params, GenerateProcurementListInput)
        else GenerateProcurementListInput.model_validate(params)
    )
    items = []

    for shortage in payload.shortages:
        supplier_quotes = payload.supplier_quotes or LOCAL_SUPPLIER_QUOTES
        quotes = [quote for quote in supplier_quotes if quote["ingredient"] == shortage.ingredient_name]
        if quotes:
            selected_quote = (
                min(quotes, key=lambda quote: quote["quote_price"])
                if payload.prefer_lowest_quote
                else quotes[0]
            )
            supplier = selected_quote["supplier"]
            unit_price = float(selected_quote["quote_price"])
        else:
            inventory = _inventory_by_name(shortage.ingredient_name, payload.inventory_items)
            supplier = "manual_purchase"
            unit_price = float(inventory["unit_price"]) if inventory else 0.0

        subtotal = round(shortage.quantity * unit_price, 2)
        items.append(
            ProcurementItem(
                ingredient_name=shortage.ingredient_name,
                quantity=shortage.quantity,
                unit=shortage.unit,
                supplier=supplier,
                unit_price=unit_price,
                subtotal=subtotal,
            )
        )

    total_price = round(sum(item.subtotal for item in items), 2)
    return GenerateProcurementListOutput(items=items, total_price=total_price)


def nutrition_check(params: NutritionCheckInput | dict[str, Any]) -> NutritionCheckOutput:
    payload = params if isinstance(params, NutritionCheckInput) else NutritionCheckInput.model_validate(params)
    total_calories = 0
    total_protein = 0.0
    warnings = []

    for item in payload.dishes:
        dish = _dish_by_name(item.dish_name, payload.dish_catalog)
        if dish is None:
            warnings.append(f"Unknown dish skipped: {item.dish_name}")
            continue
        total_calories += int(dish["calories"]) * item.servings
        total_protein += float(dish["protein"]) * item.servings

    calories_per_person = round(total_calories / payload.people_count, 2)
    protein_per_person = round(total_protein / payload.people_count, 2)
    if calories_per_person < 450:
        warnings.append("Calories per person are low for a main meal.")
    if calories_per_person > 900:
        warnings.append("Calories per person are high for a main meal.")
    if protein_per_person < 20:
        warnings.append("Protein per person is lower than expected.")

    return NutritionCheckOutput(
        total_calories=total_calories,
        total_protein=round(total_protein, 2),
        calories_per_person=calories_per_person,
        protein_per_person=protein_per_person,
        is_balanced=not warnings,
        warnings=warnings,
    )


def export_plan(params: ExportPlanInput | dict[str, Any]) -> ExportPlanOutput:
    payload = params if isinstance(params, ExportPlanInput) else ExportPlanInput.model_validate(params)
    data = {
        "menu_plan": payload.menu_plan,
        "procurement_list": payload.procurement_list,
    }

    if payload.format == "json":
        return ExportPlanOutput(
            format="json",
            content=json.dumps(data, ensure_ascii=False, indent=2),
            file_extension=".json",
        )

    lines = ["# Catering Menu Plan", "", "## Menu Plan"]
    for key, value in payload.menu_plan.items():
        lines.append(f"- {key}: {value}")
    lines.extend(["", "## Procurement List"])
    if payload.procurement_list:
        for item in payload.procurement_list:
            lines.append(
                f"- {item.get('ingredient_name')}: {item.get('quantity')} "
                f"{item.get('unit')} from {item.get('supplier')}, subtotal {item.get('subtotal')}"
            )
    else:
        lines.append("- No procurement needed.")

    return ExportPlanOutput(format="markdown", content="\n".join(lines), file_extension=".md")


def analyze_sales(context: dict[str, Any]) -> dict[str, Any]:
    return {
        "tool": "sales_analysis",
        "findings": [
            "Today revenue is 8560, with 186 orders and an average order value of 46.02.",
            "Chicken Power Bowl, Tomato Beef Pasta and Lemon Tea are the top sellers.",
        ],
    }


def generate_campaign(context: dict[str, Any]) -> dict[str, Any]:
    return {
        "tool": "campaign_generator",
        "recommendations": [
            {
                "type": "campaign",
                "title": "Launch a Chicken Power Bowl lunch combo",
                "reason": "Pairing a high-protein main dish with a drink can improve lunch AOV.",
                "confidence": 0.78,
            }
        ],
    }
