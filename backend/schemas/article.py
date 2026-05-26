from datetime import datetime
from pydantic import BaseModel, Field


class ArticleOut(BaseModel):
    id: str
    title: str
    content_markdown: str = ""
    content_html: str = ""
    content_type: str
    cover_image_url: str | None = None
    cover_image_media_id: str | None = None
    status: str
    wechat_media_id: str | None = None
    source_topic: str | None = None
    deepseek_model: str | None = None
    deepseek_tokens: int | None = None
    scheduled_at: datetime | None = None
    published_at: datetime | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ArticleUpdate(BaseModel):
    title: str | None = None
    content_markdown: str | None = None
    content_type: str | None = None
    cover_image_url: str | None = None


class ArticleListResponse(BaseModel):
    items: list[ArticleOut]
    total: int
    page: int
    size: int
