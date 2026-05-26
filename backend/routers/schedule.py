from fastapi import APIRouter, HTTPException
from ..schemas.schedule import ScheduleCreate, ScheduleUpdate, ScheduleOut
from ..services.scheduler_service import scheduler_service

router = APIRouter(prefix="/api/v1/schedules", tags=["schedules"])

_schedules_store: dict[str, dict] = {}

# Default schedules
DEFAULTS = {
    "product_review": "0 9 * * 1",
    "usage_tips": "0 9 * * 2",
    "comparison": "0 9 * * 3",
    "outdoor_scenario": "0 9 * * 4",
    "industry_news": "0 9 * * 5",
}


def _init_defaults():
    if not _schedules_store:
        for ct, cron in DEFAULTS.items():
            jid = f"schedule_{ct}"
            _schedules_store[jid] = {"content_type": ct, "cron": cron}
            scheduler_service.add_job(jid, ct, cron)


@router.get("")
async def list_schedules():
    _init_defaults()
    jobs = scheduler_service.list_jobs()
    if not jobs:
        for jid, meta in _schedules_store.items():
            jobs.append({"id": jid, "content_type": meta["content_type"], "cron": meta["cron"], "next_run": None})
    return jobs


@router.post("")
async def create_schedule(data: ScheduleCreate):
    jid = f"schedule_{data.content_type}"
    _schedules_store[jid] = {"content_type": data.content_type, "cron": data.cron_expression}
    scheduler_service.add_job(jid, data.content_type, data.cron_expression)
    return {"id": jid, "ok": True}


@router.put("/{schedule_id}")
async def update_schedule(schedule_id: str, data: ScheduleUpdate):
    if schedule_id not in _schedules_store:
        raise HTTPException(status_code=404, detail="Schedule not found")
    meta = _schedules_store[schedule_id]
    if data.content_type:
        meta["content_type"] = data.content_type
    if data.cron_expression:
        meta["cron"] = data.cron_expression
    scheduler_service.add_job(schedule_id, meta["content_type"], meta["cron"])
    return {"id": schedule_id, "ok": True}


@router.delete("/{schedule_id}")
async def delete_schedule(schedule_id: str):
    if schedule_id in _schedules_store:
        scheduler_service.remove_job(schedule_id)
        del _schedules_store[schedule_id]
    return {"ok": True}


@router.post("/{schedule_id}/run-now")
async def run_schedule_now(schedule_id: str):
    if schedule_id not in _schedules_store:
        raise HTTPException(status_code=404, detail="Schedule not found")
    content_type = _schedules_store[schedule_id]["content_type"]
    result = await scheduler_service.run_now(content_type)
    return result
