import re
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from ..database import get_db
from ..models.article import Article
from ..schemas.wechat import WeChatPreviewRequest
from ..services.wechat_service import wechat_service
from ..config import settings
from datetime import datetime

router = APIRouter(prefix="/api/v1/wechat", tags=["wechat"])


@router.get("/credentials/status")
async def check_credentials():
    configured = bool(settings.wechat_app_id and settings.wechat_app_secret)
    if not configured:
        return {"configured": False, "token_valid": False}
    try:
        token = await wechat_service.get_access_token()
        return {"configured": True, "token_valid": True, "token_prefix": token[:8] + "..."}
    except Exception as e:
        return {"configured": True, "token_valid": False, "error": str(e)}


def _local_to_fs_path(url: str) -> str | None:
    """Convert /api/v1/images/local/filename to filesystem path."""
    if not url or not url.startswith("/api/v1/images/local/"):
        return None
    from ..services.image_service import IMAGES_DIR
    filename = url.split("/")[-1]
    return str(IMAGES_DIR / filename)


async def _upload_inline_images(html: str) -> str:
    """Find all local images in HTML, upload to WeChat, replace URLs with CDN URLs."""
    from ..services.image_service import IMAGES_DIR

    pattern = re.compile(
        r'(<img[^>]*?(?:src|data-src)=")(/api/v1/images/local/([^"]+))(")',
        re.IGNORECASE,
    )
    replacements: dict[str, str] = {}

    for match in pattern.finditer(html):
        prefix, url, filename, suffix = match.groups()
        if url in replacements:
            continue
        fs_path = str(IMAGES_DIR / filename)
        if not Path(fs_path).exists():
            print(f"[WeChat] Image not found, skipping: {fs_path}")
            continue
        try:
            result = await wechat_service.upload_permanent_material(fs_path)
            cdn_url = result.get("url", "")
            if cdn_url:
                replacements[url] = cdn_url
                print(f"[WeChat] Uploaded inline image: {filename} -> {cdn_url[:60]}...")
        except Exception as e:
            print(f"[WeChat] Inline image upload failed ({filename}): {e}")

    for local_url, cdn_url in replacements.items():
        html = html.replace(local_url, cdn_url)
    return html


@router.post("/articles/{article_id}/upload-draft")
async def upload_to_draft(article_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Article).where(Article.id == article_id))
    article = result.scalar_one_or_none()
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")

    from ..services.image_service import IMAGES_DIR

    # Upload cover image first if needed
    if article.cover_image_url and not article.cover_image_media_id:
        cover_path = _local_to_fs_path(article.cover_image_url) or article.cover_image_url
        try:
            if not Path(cover_path).exists():
                raise HTTPException(status_code=400, detail=f"Cover image file not found: {cover_path}")
            img_data = await wechat_service.upload_permanent_material(cover_path)
            article.cover_image_media_id = img_data.get("media_id", "")
            article.cover_image_url = img_data.get("url", article.cover_image_url)
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Cover image upload failed: {e}")

    # Create draft
    thumb_id = article.cover_image_media_id or ""
    if not thumb_id:
        raise HTTPException(status_code=400, detail="No cover image. Please generate an article with images first.")

    try:
        content_html = await _upload_inline_images(article.content_html)
        title = article.title.strip()
        if len(title) > 64:
            title = title[:62] + ".."
        media_id = await wechat_service.add_draft(
            title=title,
            content_html=content_html,
            thumb_media_id=thumb_id,
        )
        article.wechat_media_id = media_id
        article.content_html = content_html
        article.status = "previewed"
        await db.commit()
        return {"media_id": media_id, "ok": True}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Draft upload failed: {e}")


@router.post("/articles/{article_id}/preview")
async def preview_article(article_id: str, req: WeChatPreviewRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Article).where(Article.id == article_id))
    article = result.scalar_one_or_none()
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    if not article.wechat_media_id:
        raise HTTPException(status_code=400, detail="Upload to draft first before preview")

    try:
        resp = await wechat_service.preview_draft(article.wechat_media_id, req.wxname)
        return resp
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Preview failed: {e}")


@router.post("/articles/{article_id}/publish")
async def publish_article(article_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Article).where(Article.id == article_id))
    article = result.scalar_one_or_none()
    if not article:
        raise HTTPException(status_code=404, detail="Article not found")
    if not article.wechat_media_id:
        raise HTTPException(status_code=400, detail="Upload to draft first before publishing")

    try:
        resp = await wechat_service.publish(article.wechat_media_id)
        article.status = "published"
        article.published_at = datetime.utcnow()
        await db.commit()
        return resp
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Publish failed: {e}")


@router.delete("/drafts/{media_id}")
async def delete_draft(media_id: str):
    try:
        resp = await wechat_service.delete_draft(media_id)
        return resp
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Delete draft failed: {e}")
