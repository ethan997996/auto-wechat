import asyncio
from datetime import datetime
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from .generation_service import run_generation_pipeline
from ..config import settings


class SchedulerService:
    def __init__(self):
        self.scheduler = AsyncIOScheduler()
        self._jobs: dict = {}

    def start(self):
        self.scheduler.start()

    def add_job(self, job_id: str, content_type: str, cron_expr: str):
        """Add a scheduled job."""
        job = self.scheduler.add_job(
            func=self._execute_job,
            trigger=CronTrigger.from_crontab(cron_expr),
            args=[content_type],
            id=job_id,
            replace_existing=True,
        )
        self._jobs[job_id] = {"content_type": content_type, "cron": cron_expr}

    def remove_job(self, job_id: str):
        self.scheduler.remove_job(job_id)
        self._jobs.pop(job_id, None)

    def list_jobs(self) -> list[dict]:
        jobs_info = []
        for jid, meta in self._jobs.items():
            job = self.scheduler.get_job(jid)
            jobs_info.append({
                "id": jid,
                "content_type": meta["content_type"],
                "cron": meta["cron"],
                "next_run": job.next_run_time.isoformat() if job and job.next_run_time else None,
            })
        return jobs_info

    async def run_now(self, content_type: str) -> dict:
        """Manually trigger generation now."""
        task_id = f"manual_{content_type}_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
        await self._execute_job(content_type)
        return {"task_id": task_id, "content_type": content_type}

    async def _execute_job(self, content_type: str):
        """Execute a scheduled job."""
        if not settings.deepseek_api_key:
            print(f"[Scheduler] DeepSeek API key not configured, skipping {content_type}")
            return
        try:
            task_id = f"sched_{content_type}_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
            await run_generation_pipeline(
                task_id=task_id,
                content_type=content_type,
            )
            print(f"[Scheduler] Job completed: {content_type}")
        except Exception as e:
            print(f"[Scheduler] Job failed: {content_type} - {e}")


scheduler_service = SchedulerService()
