from sqlalchemy.orm import Session

from backend.app.schemas.dashboard import DashboardSummary


def get_dashboard_summary(db: Session, store_id: int = 1) -> DashboardSummary:
    # MVP 阶段先返回稳定 demo 数据，后续替换为真实聚合 SQL。
    return DashboardSummary(
        store_id=store_id,
        revenue_today=8560.0,
        order_count_today=186,
        average_order_value=46.02,
        low_stock_count=3,
        top_items=["招牌牛肉饭", "香辣鸡腿堡", "柠檬茶"],
    )
