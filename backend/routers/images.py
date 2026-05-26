import json
import os
from pathlib import Path
from fastapi import APIRouter, Query, HTTPException
from fastapi.responses import FileResponse
from ..schemas.image_search import ImageSearchResult, UnsplashPhoto, ImageDownloadRequest
from ..services.image_service import image_service, IMAGES_DIR

router = APIRouter(prefix="/api/v1/images", tags=["images"])


@router.get("/local/{filename:path}")
async def serve_local_image(filename: str):
    """Serve downloaded/cached images."""
    filepath = IMAGES_DIR / filename
    if not filepath.exists():
        raise HTTPException(status_code=404, detail="Image not found")
    return FileResponse(str(filepath))


@router.get("/search")
async def search_images(
    query: str = Query(..., min_length=1),
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=30),
):
    try:
        data = await image_service.search_photos(query, page=page, per_page=per_page)
        results = []
        for item in data.get("results", []):
            results.append(UnsplashPhoto(
                id=item["id"],
                description=item.get("description") or item.get("alt_description", ""),
                url_raw=item["urls"]["raw"],
                url_regular=item["urls"]["regular"],
                url_small=item["urls"]["small"],
                width=item["width"],
                height=item["height"],
                photographer=item["user"]["name"],
                photographer_url=item["user"]["links"]["html"],
            ))
        return ImageSearchResult(total=data.get("total", 0), results=results)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Image search failed: {e}")


@router.post("/download")
async def download_image(req: ImageDownloadRequest):
    try:
        local_path = await image_service.download_and_resize(
            req.url, target_width=req.width, target_height=req.height, crop=req.crop
        )
        return {"local_path": local_path, "ok": True}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Image download failed: {e}")
