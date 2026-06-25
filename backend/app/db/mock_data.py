from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models.ops import Dish, Ingredient, Supplier


MOCK_DISHES = [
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

MOCK_INGREDIENTS = [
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

MOCK_SUPPLIER_QUOTES = [
    {"name": "Green Fresh", "ingredient": "chicken_breast", "quote_price": 23.5},
    {"name": "Green Fresh", "ingredient": "ground_beef", "quote_price": 57.0},
    {"name": "City Grain", "ingredient": "pasta", "quote_price": 11.5},
    {"name": "Harbor Seafood", "ingredient": "shrimp", "quote_price": 70.0},
    {"name": "Harbor Seafood", "ingredient": "fish", "quote_price": 45.0},
    {"name": "Daily Produce", "ingredient": "avocado", "quote_price": 7.2},
    {"name": "Daily Produce", "ingredient": "lemon", "quote_price": 1.6},
    {"name": "Local Market", "ingredient": "tofu", "quote_price": 7.8},
    {"name": "Local Market", "ingredient": "mushroom", "quote_price": 17.5},
]


def seed_mock_data(db: Session) -> None:
    existing_dish_names = set(db.scalars(select(Dish.name)).all())
    existing_ingredient_names = set(db.scalars(select(Ingredient.name)).all())

    dishes = [Dish(**item) for item in MOCK_DISHES if item["name"] not in existing_dish_names]
    ingredients = [
        Ingredient(**item)
        for item in MOCK_INGREDIENTS
        if item["name"] not in existing_ingredient_names
    ]

    db.add_all(dishes + ingredients)
    db.flush()

    ingredient_by_name = {
        ingredient.name: ingredient for ingredient in db.scalars(select(Ingredient)).all()
    }
    existing_supplier_keys = {
        (supplier.name, supplier.ingredient_id) for supplier in db.scalars(select(Supplier)).all()
    }
    suppliers = []
    for item in MOCK_SUPPLIER_QUOTES:
        ingredient = ingredient_by_name[item["ingredient"]]
        supplier_key = (item["name"], ingredient.id)
        if supplier_key in existing_supplier_keys:
            continue
        suppliers.append(
            Supplier(
                name=item["name"],
                ingredient_id=ingredient.id,
                quote_price=item["quote_price"],
            )
        )

    db.add_all(suppliers)
    db.commit()
