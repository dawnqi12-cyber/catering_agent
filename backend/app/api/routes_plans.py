from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.agent.graph import restaurant_ops_graph
from backend.app.core.database import get_db
from backend.app.db.mock_data import seed_mock_data
from backend.app.models.ops import Dish, Ingredient, MenuPlan, ProcurementOrder, Supplier
from backend.app.schemas.plan import (
    ApprovePlanResponse,
    DishRead,
    GeneratePlanRequest,
    PlanResponse,
    ProcurementOrderRead,
)

router = APIRouter()


def _build_user_goal(payload: GeneratePlanRequest) -> str:
    parts = [
        f"Plan {payload.days} day menu for {payload.people_count} people",
        f"budget {payload.budget}",
    ]
    if payload.dietary_restrictions:
        parts.append("restrictions " + ", ".join(payload.dietary_restrictions))
    if payload.tags:
        parts.append("tags " + ", ".join(payload.tags))
    return ", ".join(parts)


def _build_agent_context(db: Session) -> dict[str, list[dict[str, Any]]]:
    dishes = [
        {
            "name": dish.name,
            "category": dish.category,
            "price": dish.price,
            "calories": dish.calories,
            "protein": dish.protein,
            "tags": dish.tags,
            "allergens": dish.allergens,
        }
        for dish in db.scalars(select(Dish).order_by(Dish.name)).all()
    ]
    inventory_items = [
        {
            "name": ingredient.name,
            "unit": ingredient.unit,
            "stock_quantity": ingredient.stock_quantity,
            "unit_price": ingredient.unit_price,
        }
        for ingredient in db.scalars(select(Ingredient).order_by(Ingredient.name)).all()
    ]
    supplier_quotes = [
        {
            "supplier": supplier.name,
            "ingredient": supplier.ingredient.name,
            "quote_price": supplier.quote_price,
        }
        for supplier in db.scalars(select(Supplier).order_by(Supplier.name)).all()
    ]
    return {
        "dishes": dishes,
        "inventory_items": inventory_items,
        "supplier_quotes": supplier_quotes,
    }


def _get_procurement_order(db: Session, plan_id: int) -> ProcurementOrder | None:
    return db.scalar(
        select(ProcurementOrder)
        .where(ProcurementOrder.menu_plan_id == plan_id)
        .order_by(ProcurementOrder.created_at.desc())
    )


def _build_plan_response(db: Session, plan: MenuPlan) -> PlanResponse:
    result: dict[str, Any] = plan.generated_result or {}
    procurement_order = _get_procurement_order(db, plan.id)
    final_output = result.get("final_output", {})

    return PlanResponse(
        id=plan.id,
        status=plan.status,
        people_count=plan.people_count,
        days=plan.days,
        budget=plan.budget,
        dietary_restrictions=plan.dietary_restrictions,
        needs_human_review=result.get("needs_human_review", False),
        review_reason=result.get("review_reason", []),
        menu_plan=final_output.get("menu_plan", result.get("menu_plan", {})),
        budget_result=final_output.get("budget_result", result.get("budget_result", {})),
        inventory_result=final_output.get("inventory_result", result.get("inventory_result", {})),
        procurement_result=final_output.get(
            "procurement_result", result.get("procurement_result", {})
        ),
        procurement_order=(
            ProcurementOrderRead.model_validate(procurement_order) if procurement_order else None
        ),
        exported_plan=result.get("exported_plan", ""),
        created_at=plan.created_at,
    )


@router.post("/plans/generate", response_model=PlanResponse, status_code=status.HTTP_201_CREATED)
def generate_plan(
    payload: GeneratePlanRequest,
    db: Session = Depends(get_db),
) -> PlanResponse:
    if db.scalar(select(Dish.id).limit(1)) is None:
        seed_mock_data(db)

    user_goal = _build_user_goal(payload)
    result = restaurant_ops_graph.invoke(
        {
            "store_id": 1,
            "user_goal": user_goal,
            "request": payload.model_dump(),
            "context": _build_agent_context(db),
        }
    )

    if result.get("errors"):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail={"message": "Agent failed to generate a valid plan.", "errors": result["errors"]},
        )

    plan_status = "pending_review" if result.get("needs_human_review") else "ready"
    menu_plan = MenuPlan(
        people_count=payload.people_count,
        days=payload.days,
        budget=payload.budget,
        dietary_restrictions=payload.dietary_restrictions,
        generated_result=result,
        status=plan_status,
    )
    db.add(menu_plan)
    db.flush()

    procurement_result = result.get("procurement_result", {})
    procurement_items = procurement_result.get("items", [])
    if procurement_items:
        db.add(
            ProcurementOrder(
                menu_plan_id=menu_plan.id,
                items=procurement_items,
                total_price=procurement_result.get("total_price", 0),
                status="draft",
                note="Generated by RestaurantOps Agent.",
            )
        )

    db.commit()
    db.refresh(menu_plan)
    return _build_plan_response(db, menu_plan)


@router.get("/plans/{plan_id}", response_model=PlanResponse)
def read_plan(
    plan_id: int,
    db: Session = Depends(get_db),
) -> PlanResponse:
    plan = db.get(MenuPlan, plan_id)
    if plan is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Plan not found.")
    return _build_plan_response(db, plan)


@router.post("/plans/{plan_id}/approve", response_model=ApprovePlanResponse)
def approve_plan(
    plan_id: int,
    db: Session = Depends(get_db),
) -> ApprovePlanResponse:
    plan = db.get(MenuPlan, plan_id)
    if plan is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Plan not found.")

    plan.status = "approved"
    generated_result = dict(plan.generated_result or {})
    generated_result["approval_status"] = "approved"
    plan.generated_result = generated_result

    procurement_order = _get_procurement_order(db, plan.id)
    if procurement_order is not None:
        procurement_order.status = "approved"

    db.commit()
    return ApprovePlanResponse(id=plan.id, status=plan.status, message="Plan approved.")


@router.get("/dishes", response_model=list[DishRead])
def list_dishes(db: Session = Depends(get_db)) -> list[DishRead]:
    if db.scalar(select(Dish.id).limit(1)) is None:
        seed_mock_data(db)
    return list(db.scalars(select(Dish).order_by(Dish.category, Dish.name)).all())
