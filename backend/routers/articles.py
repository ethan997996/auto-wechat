from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession
from ..database import get_db
from ..models.article import Article
from ..schemas.article import ArticleOut, ArticleUpdate, ArticleListResponse

router = APIRouter(prefix="/api/v1/articles", tags=["articles"])


@router.get("", response_model=ArticleListResponse)
async def list_articles(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    status: str | None = None,
    content_type: str | None = None,
    q: str | None = None,
    db: AsyncSession = Depends(get_db),
):
    stmt = select(Article)
    count_stmt = select(func.count(Article.id))

    if status:
        stmt = stmt.where(Article.status == status)
        count_stmt = count_stmt.where(Article.status == status)
    if content_type:
        stmt = stmt.where(Article.content_type == content_type)
        count_stmt = count_stmt.where(Article.content_type == content_type)
    if q:
        stmt = stmt.where(Article.title.contains(q))
        count_stmt = count_stmt.where(Article.title.contains(q))

    # Get total count
    total_result = await db.execute(count_stmt)
    total = total_result.scalar() or 0

    # Get paginated results
    stmt = stmt.order_by(Article.created_at.desc()).offset((page - 1) * size).limit(size)
    result = await db.execute(stmt)
    items = result.scalars().all()

    return ArticleListResponse(
        items=[ArticleOut.model_validate(a) for a in items],
        total=total,
        page=page,
        size=size,
    )


@router.get("/{article_id}", response_model=ArticleOut)
async def get_article(article_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Article).where(Article.id == article_id))
    article = result.scalar_one_or_none()
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    return ArticleOut.model_validate(article)


@router.put("/{article_id}", response_model=ArticleOut)
async def update_article(article_id: str, data: ArticleUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Article).where(Article.id == article_id))
    article = result.scalar_one_or_none()
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")

    if data.title is not None:
        article.title = data.title
    if data.content_markdown is not None:
        article.content_markdown = data.content_markdown
        # Re-render HTML when markdown changes
        from ..utils.markdown_to_wechat import markdown_to_wechat_html
        article.content_html = markdown_to_wechat_html(data.content_markdown)
    if data.content_type is not None:
        article.content_type = data.content_type
    if data.cover_image_url is not None:
        article.cover_image_url = data.cover_image_url

    article.updated_at = datetime.utcnow()
    await db.commit()
    await db.refresh(article)
    return ArticleOut.model_validate(article)


@router.delete("/{article_id}")
async def delete_article(article_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Article).where(Article.id == article_id))
    article = result.scalar_one_or_none()
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    if article.status == "published":
        raise HTTPException(status_code=400, detail="Cannot delete published article")
    await db.delete(article)
    await db.commit()
    return {"ok": True}
