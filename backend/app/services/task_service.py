from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.models.task import OperationTask


def list_tasks(db: Session, store_id: int | None = None) -> list[OperationTask]:
    stmt = select(OperationTask).order_by(OperationTask.created_at.desc())
    if store_id is not None:
        stmt = stmt.where(OperationTask.store_id == store_id)
    return list(db.scalars(stmt).all())
