from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from ..db import get_db
from .. import models

router = APIRouter()


@router.get("/")
async def list_audit(limit: int = 100, db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(models.AuditLog).order_by(models.AuditLog.timestamp.desc()).limit(limit))
    logs = res.scalars().all()
    return [{
        "event_id": l.event_id,
        "actor_id": l.actor_id,
        "action": l.action,
        "target_id": l.target_id,
        "timestamp": l.timestamp,
        "signed_hash": l.signed_hash,
        "details": l.details,
    } for l in logs]