"""Scheduled jobs called over HTTP, for serverless hosting (Vercel Cron) where no
background loop can run. Vercel sends `Authorization: Bearer <CRON_SECRET>`."""

import hmac

from fastapi import APIRouter, Header, HTTPException

from app import jobs
from app.config import settings

router = APIRouter(prefix="/cron", tags=["system"])


@router.get("/daily")
def daily(authorization: str | None = Header(default=None)) -> dict:
    if not settings.cron_secret or not hmac.compare_digest(authorization or "", f"Bearer {settings.cron_secret}"):
        raise HTTPException(status_code=401, detail="Not allowed")
    return {"daily": jobs.run_daily(), "frequent": jobs.run_frequent()}
