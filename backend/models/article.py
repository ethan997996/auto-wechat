import uuid
from datetime import datetime
from sqlalchemy import String, Text, DateTime, Integer, Boolean, Index
from sqlalchemy.orm import Mapped, mapped_column
from ..database import Base


def gen_uuid() -> str:
    return uuid.uuid4().hex


class Article(Base):
    __tablename__ = "articles"

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=gen_uuid)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    content_markdown: Mapped[str] = mapped_column(Text, nullable=False, default="")
    content_html: Mapped[str] = mapped_column(Text, nullable=False, default="")
    content_type: Mapped[str] = mapped_column(String(30), nullable=False, index=True, default="product_review")
    cover_image_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    cover_image_media_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    status: Mapped[str] = mapped_column(String(20), nullable=False, index=True, default="draft")
    wechat_media_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    source_topic: Mapped[str | None] = mapped_column(String(200), nullable=True)
    deepseek_model: Mapped[str | None] = mapped_column(String(50), nullable=True)
    deepseek_tokens: Mapped[int | None] = mapped_column(Integer, nullable=True)
    scheduled_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, index=True)
    published_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    __table_args__ = (
        Index("ix_status_created", "status", "created_at"),
    )
