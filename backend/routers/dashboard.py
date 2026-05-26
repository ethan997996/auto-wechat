from fastapi import APIRouter, Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from ..database import get_db
from ..models.article import Article

router = APIRouter(prefix="/api/v1/dashboard", tags=["dashboard"])


@router.get("/stats")
async def get_stats(db: AsyncSession = Depends(get_db)):
    # Total articles
    total_result = await db.execute(select(func.count(Article.id)))
    total = total_result.scalar() or 0

    # Draft count
    draft_result = await db.execute(select(func.count(Article.id)).where(Article.status == "draft"))
    draft_count = draft_result.scalar() or 0

    # Published count
    pub_result = await db.execute(select(func.count(Article.id)).where(Article.status == "published"))
    published_count = pub_result.scalar() or 0

    # Scheduled count
    sched_result = await db.execute(select(func.count(Article.id)).where(Article.status == "scheduled"))
    scheduled_count = sched_result.scalar() or 0

    # Total tokens
    tokens_result = await db.execute(select(func.coalesce(func.sum(Article.deepseek_tokens), 0)))
    total_tokens = tokens_result.scalar() or 0

    # Recent articles
    recent_stmt = select(Article).order_by(Article.created_at.desc()).limit(5)
    recent_result = await db.execute(recent_stmt)
    recent = recent_result.scalars().all()

    return {
        "total_articles": total,
        "draft_count": draft_count,
        "published_count": published_count,
        "scheduled_count": scheduled_count,
        "total_tokens_used": total_tokens,
        "next_scheduled": None,
        "recent_articles": [
            {
                "id": a.id,
                "title": a.title,
                "content_type": a.content_type,
                "status": a.status,
                "created_at": a.created_at.isoformat() if a.created_at else None,
            }
            for a in recent
        ],
    }
