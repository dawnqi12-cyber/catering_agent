from datetime import datetime

from pydantic import BaseModel


class TaskRead(BaseModel):
    id: int
    store_id: int
    title: str
    description: str
    task_type: str
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}
