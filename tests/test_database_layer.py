from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from backend.app import models  # noqa: F401 - register SQLAlchemy models
from backend.app.core.database import Base
from backend.app.db.mock_data import seed_mock_data
from backend.app.models.ops import Dish, Ingredient, MenuPlan, ProcurementOrder, Supplier


def build_test_session():
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    testing_session_local = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)
    return testing_session_local()


def test_seed_mock_data_creates_dishes_ingredients_and_suppliers():
    db = build_test_session()

    seed_mock_data(db)

    assert len(db.scalars(select(Dish)).all()) >= 5
    assert len(db.scalars(select(Ingredient)).all()) >= 5
    assert len(db.scalars(select(Supplier)).all()) >= 5
    assert db.scalar(select(Dish).where(Dish.name == "Chicken Power Bowl")) is not None
    assert db.scalar(select(Ingredient).where(Ingredient.name == "chicken_breast")) is not None


def test_seed_mock_data_backfills_required_demo_data_when_database_is_not_empty():
    db = build_test_session()
    db.add(
        Dish(
            name="Legacy Local Dish",
            category="legacy",
            price=10.0,
            calories=300,
            protein=12.0,
            tags=["legacy"],
            allergens=[],
        )
    )
    db.commit()

    seed_mock_data(db)

    assert db.scalar(select(Dish).where(Dish.name == "Legacy Local Dish")) is not None
    assert db.scalar(select(Dish).where(Dish.name == "Chicken Power Bowl")) is not None
    assert db.scalar(select(Ingredient).where(Ingredient.name == "chicken_breast")) is not None


def test_menu_plan_and_procurement_order_can_be_persisted():
    db = build_test_session()
    seed_mock_data(db)

    menu_plan = MenuPlan(
        people_count=20,
        days=3,
        budget=1800.0,
        dietary_restrictions=["no_beef", "avoid_shellfish"],
        generated_result={"days": [{"day": 1, "dishes": ["Chicken Power Bowl"]}]},
    )
    db.add(menu_plan)
    db.flush()

    order = ProcurementOrder(
        menu_plan_id=menu_plan.id,
        items=[
            {"ingredient": "chicken_breast", "quantity": 6, "unit": "kg", "unit_price": 23.5},
            {"ingredient": "tofu", "quantity": 4, "unit": "kg", "unit_price": 7.8},
        ],
        total_price=172.2,
    )
    db.add(order)
    db.commit()

    saved_order = db.scalar(select(ProcurementOrder).where(ProcurementOrder.id == order.id))

    assert saved_order is not None
    assert saved_order.menu_plan_id == menu_plan.id
    assert saved_order.items[0]["ingredient"] == "chicken_breast"
    assert saved_order.total_price == 172.2
