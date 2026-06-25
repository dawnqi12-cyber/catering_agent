from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.agent.graph import restaurant_ops_graph
from backend.app.core.database import get_db
from backend.app.models.agent import AgentRun
from backend.app.models.task import OperationTask
from backend.app.schemas.agent import AgentRunRequest, AgentRunResponse

router = APIRouter()


@router.post("/runs", response_model=AgentRunResponse)
def create_agent_run(
    payload: AgentRunRequest,
    db: Session = Depends(get_db),
) -> AgentRunResponse:
    result = restaurant_ops_graph.invoke(
        {
            "store_id": payload.store_id,
            "user_goal": payload.user_goal,
        }
    )

    agent_run = AgentRun(
        store_id=payload.store_id,
        user_goal=payload.user_goal,
        status="completed",
        result_json=result,
    )
    db.add(agent_run)
    db.flush()

    for task_title in result.get("tasks", []):
        db.add(
            OperationTask(
                agent_run_id=agent_run.id,
                store_id=payload.store_id,
                title=task_title,
                description="由 RestaurantOps Agent 自动生成，等待人工确认。",
                task_type="agent_recommendation",
            )
        )

    db.commit()
    db.refresh(agent_run)

    return AgentRunResponse(
        run_id=agent_run.id,
        status=agent_run.status,
        findings=result.get("findings", []),
        recommendations=result.get("recommendations", []),
        tasks=result.get("tasks", []),
    )
