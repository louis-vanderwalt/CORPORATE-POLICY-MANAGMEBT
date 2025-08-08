from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from ..db import get_db
from .. import models

router = APIRouter()


@router.put("/{code}")
async def upsert_profile(code: str, body: dict, db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(models.JurisdictionProfile).where(models.JurisdictionProfile.jurisdiction_code == code))
    row = res.scalar_one_or_none()
    if not row:
        row = models.JurisdictionProfile(jurisdiction_code=code, **body)
        db.add(row)
    else:
        for k, v in body.items():
            setattr(row, k, v)
    await db.commit()
    return {"status": "ok"}


@router.get("/{code}")
async def get_profile(code: str, db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(models.JurisdictionProfile).where(models.JurisdictionProfile.jurisdiction_code == code))
    row = res.scalar_one_or_none()
    if not row:
        return {"error": "not_found"}
    return {
        "jurisdiction_code": row.jurisdiction_code,
        "legal_requirements": row.legal_requirements,
        "retention_min": row.retention_min,
        "retention_max": row.retention_max,
        "signature_requirements": row.signature_requirements,
    }