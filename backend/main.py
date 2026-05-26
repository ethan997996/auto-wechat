from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from .database import init_db
from .routers import articles, generation, wechat, images, templates, schedule, dashboard
from .services.scheduler_service import scheduler_service
from .config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await init_db()
    scheduler_service.start()
    yield
    # Shutdown
    scheduler_service.scheduler.shutdown()


app = FastAPI(
    title="运动相机公众号自动更新系统",
    description="Sports Camera WeChat Official Account Auto-Update System",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API routers
app.include_router(articles.router)
app.include_router(generation.router)
app.include_router(wechat.router)
app.include_router(images.router)
app.include_router(templates.router)
app.include_router(schedule.router)
app.include_router(dashboard.router)

@app.get("/api/health")
async def health():
    return {
        "status": "ok",
        "deepseek_configured": bool(settings.deepseek_api_key),
        "wechat_configured": bool(settings.wechat_app_id and settings.wechat_app_secret),
        "unsplash_configured": bool(settings.unsplash_access_key),
    }


# Serve frontend static files (built by vite) — must be last
frontend_dist = Path(__file__).resolve().parent.parent / "frontend" / "dist"
if frontend_dist.exists():
    app.mount("/", StaticFiles(directory=str(frontend_dist), html=True), name="frontend")
