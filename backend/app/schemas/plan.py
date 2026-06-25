from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class GeneratePlanRequest(BaseModel):
    people_count: int = Field(ge=1)
    days: int = Field(ge=1, le=30)
    budget: float = Field(gt=0)
    dietary_restrictions: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)


class ProcurementOrderRead(BaseModel):
    id: int
    items: list[dict[str, Any]]
    total_price: float
    status: str
    note: str
    created_at: datetime

    model_config = {"from_attributes": True}


class PlanResponse(BaseModel):
    id: int
    status: str
    people_count: int
    days: int
    budget: float
    dietary_restrictions: list[str]
    needs_human_review: bool
    review_reason: list[str]
    menu_plan: dict[str, Any]
    budget_result: dict[str, Any]
    inventory_result: dict[str, Any]
    procurement_result: dict[str, Any]
    procurement_order: ProcurementOrderRead | None
    exported_plan: str
    created_at: datetime


class ApprovePlanResponse(BaseModel):
    id: int
    status: str
    message: str


class DishRead(BaseModel):
    id: int
    name: str
    category: str
    price: float
    calories: int
    protein: float
    tags: list[str]
    allergens: list[str]

    model_config = {"from_attributes": True}
