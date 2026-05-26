from pydantic import BaseModel


class DashboardStats(BaseModel):
    total_articles: int = 0
    draft_count: int = 0
    published_count: int = 0
    scheduled_count: int = 0
    total_tokens_used: int = 0
    next_scheduled: dict | None = None
    recent_articles: list = []
