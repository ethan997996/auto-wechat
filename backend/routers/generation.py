import uuid
import asyncio
from fastapi import APIRouter
from ..schemas.generation import GenerationRequest, GenerationStatusResponse
from ..services.generation_service import run_generation_pipeline, get_progress

router = APIRouter(prefix="/api/v1/generate", tags=["generation"])


@router.post("/start")
async def start_generation(req: GenerationRequest):
    task_id = uuid.uuid4().hex[:16]

    # Launch generation in background
    asyncio.create_task(
        run_generation_pipeline(
            task_id=task_id,
            content_type=req.content_type,
            topic=req.topic,
            brand=req.brand,
            tone=req.tone,
        )
    )

    return {"task_id": task_id, "status": "started"}


@router.get("/status/{task_id}", response_model=GenerationStatusResponse)
async def get_generation_status(task_id: str):
    p = get_progress(task_id)
    return GenerationStatusResponse(
        status=p.status,
        step=p.step,
        progress=p.progress,
        message=p.message,
        article_id=p.article_id,
        error=p.error,
    )
