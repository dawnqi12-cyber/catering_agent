from pydantic import BaseModel


class DashboardSummary(BaseModel):
    store_id: int
    revenue_today: float
    order_count_today: int
    average_order_value: float
    low_stock_count: int
    top_items: list[str]
