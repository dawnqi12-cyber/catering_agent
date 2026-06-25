from pydantic import BaseModel, Field


class AgentRunRequest(BaseModel):
    store_id: int = Field(default=1)
    user_goal: str = Field(default="生成今日运营建议")


class Recommendation(BaseModel):
    type: str
    title: str
    reason: str
    confidence: float


class AgentRunResponse(BaseModel):
    run_id: int
    status: str
    findings: list[str]
    recommendations: list[Recommendation]
    tasks: list[str]
