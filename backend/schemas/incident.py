from pydantic import BaseModel, AwareDatetime


class IncidentResponse(BaseModel):
    id: int
    target: str
    scope: str
    opened_at: AwareDatetime
    closed_at: AwareDatetime | None
    agents: list[str]
    metrics: list[str]
    alert_count: int
