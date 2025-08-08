import io
import json
import zipfile
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from ..db import get_db
from .. import models
from ..schemas import EvidenceBundleRequest

router = APIRouter()


@router.post("/bundle")
async def generate_bundle(req: EvidenceBundleRequest, db: AsyncSession = Depends(get_db)):
    # gather data
    pres = await db.execute(select(models.Policy).where(models.Policy.id == req.policy_id))
    policy = pres.scalar_one_or_none()
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")
    vres = await db.execute(select(models.Version).where(models.Version.policy_id == req.policy_id))
    versions = vres.scalars().all()
    logs = []
    if req.include_audit:
        ares = await db.execute(select(models.AuditLog).where(models.AuditLog.target_id == str(req.policy_id)))
        logs = ares.scalars().all()
    attns = []
    if req.include_training:
        atres = await db.execute(select(models.Attestation).where(models.Attestation.policy_id == req.policy_id))
        attns = atres.scalars().all()

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr("policy.json", json.dumps({
            "id": policy.id,
            "title": policy.title,
            "version": policy.version,
            "state": policy.lifecycle_state,
            "content": policy.content,
        }, default=str))
        z.writestr("versions.json", json.dumps([
            {"version": v.version_number, "signed_hash": v.signed_hash, "meta": v.signature_metadata, "created_at": v.created_at} for v in versions
        ], default=str))
        z.writestr("audit_logs.json", json.dumps([
            {"actor_id": l.actor_id, "action": l.action, "timestamp": l.timestamp, "signed_hash": l.signed_hash, "details": l.details} for l in logs
        ], default=str))
        z.writestr("attestations.json", json.dumps([
            {"user_id": a.user_id, "score": a.score, "timestamp": a.timestamp, "e_signature": a.e_signature} for a in attns
        ], default=str))
    buf.seek(0)
    return StreamingResponse(buf, media_type="application/zip", headers={"Content-Disposition": f"attachment; filename=policy_{policy.id}_audit_bundle.zip"})