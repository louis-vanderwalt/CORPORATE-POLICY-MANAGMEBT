from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from ..db import get_db
from .. import models
from ..schemas import TrainingAssign, AttestationCreate
from ..services.audit import write_audit

router = APIRouter()


@router.post("/assign")
async def assign_training(payload: TrainingAssign, db: AsyncSession = Depends(get_db), current_user_id: int = 1):
    # Minimal: record compliance mapping as assigned (not storing assignments separately here)
    await write_audit(db, current_user_id, "training.assign", str(payload.training_module_id), {"policy_id": payload.policy_id, "user_ids": payload.user_ids})
    return {"status": "assigned"}


@router.post("/attest")
async def create_attestation(payload: AttestationCreate, db: AsyncSession = Depends(get_db)):
    att = models.Attestation(
        user_id=payload.user_id,
        policy_id=payload.policy_id,
        training_module_id=payload.training_module_id,
        score=payload.score,
        device_info=payload.device_info,
        ip_address=payload.ip_address,
        geolocation=payload.geolocation,
        e_signature=payload.e_signature,
    )
    db.add(att)
    await db.commit()
    await write_audit(db, payload.user_id, "training.attest", str(payload.policy_id), {"score": payload.score})
    return {"status": "ok"}