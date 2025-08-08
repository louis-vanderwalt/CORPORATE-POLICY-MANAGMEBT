from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from ..db import get_db
from .. import models

router = APIRouter()


@router.post("/{policy_id}/map")
async def add_mapping(policy_id: int, control_id: str, status: str, evidence_links: list[str] | None = None, db: AsyncSession = Depends(get_db)):
    m = models.ComplianceMapping(policy_id=policy_id, control_id=control_id, compliance_status=status, evidence_links=evidence_links or [])
    db.add(m)
    await db.commit()
    return {"status": "ok"}


@router.get("/{policy_id}")
async def list_mappings(policy_id: int, db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(models.ComplianceMapping).where(models.ComplianceMapping.policy_id == policy_id))
    rows = res.scalars().all()
    return [{"control_id": r.control_id, "status": r.compliance_status, "evidence_links": r.evidence_links} for r in rows]