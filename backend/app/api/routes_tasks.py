from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.schemas.task import TaskRead
from backend.app.services.task_service import list_tasks

router = APIRouter()


@router.get("", response_model=list[TaskRead])
def read_tasks(
    store_id: int | None = None,
    db: Session = Depends(get_db),
) -> list[TaskRead]:
    return list_tasks(db=db, store_id=store_id)
