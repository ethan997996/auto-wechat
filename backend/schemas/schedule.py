from datetime import datetime
from pydantic import BaseModel, Field


class ScheduleCreate(BaseModel):
    content_type: str = Field(description="Content type")
    cron_expression: str = Field(default="0 9 * * 1", description="Cron expression")


class ScheduleUpdate(BaseModel):
    content_type: str | None = None
    cron_expression: str | None = None
    is_active: bool | None = None


class ScheduleOut(BaseModel):
    id: str
    content_type: str
    cron: str
    next_run: str | None
