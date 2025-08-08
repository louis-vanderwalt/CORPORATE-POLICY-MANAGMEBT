from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from ..db import get_db
from .. import models
from ..schemas import PolicyCreate, PolicyOut
from ..services import state_machine
from ..services.kms import KeyManager
from ..services.audit import write_audit

router = APIRouter()


@router.get("/", response_model=list[PolicyOut])
async def list_policies(db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(models.Policy))
    return res.scalars().all()


@router.post("/", response_model=PolicyOut)
async def create_policy(payload: PolicyCreate, db: AsyncSession = Depends(get_db), current_user_id: int = 1):
    policy = models.Policy(
        title=payload.title,
        short_title=payload.short_title,
        scope=payload.scope,
        classification=payload.classification,
        tags=payload.tags,
        version="1.0.0",
        lifecycle_state="Draft",
        jurisdiction_list=payload.jurisdiction_list,
        related_docs=payload.related_docs,
        attachments=payload.attachments,
        content=payload.content,
        author_id=current_user_id,
        change_summary=payload.change_summary,
    )
    db.add(policy)
    await db.flush()
    # Create initial Version with signed hash of content
    kms = KeyManager()
    sig = kms.sign_text(policy.content)
    version = models.Version(
        policy_id=policy.id,
        version_number=policy.version,
        change_set={"summary": payload.change_summary or "initial"},
        created_by=current_user_id,
        signed_hash=sig["signature"],
        signature_metadata={"algorithm": sig["algorithm"]},
    )
    db.add(version)
    await db.commit()
    await db.refresh(policy)
    await write_audit(db, current_user_id, "policy.create", str(policy.id), {"classification": policy.classification})
    return policy


@router.get("/{policy_id}", response_model=PolicyOut)
async def get_policy(policy_id: int, db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(models.Policy).where(models.Policy.id == policy_id))
    policy = res.scalar_one_or_none()
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")
    return policy


@router.post("/{policy_id}/transition/{target_state}", response_model=PolicyOut)
async def transition_policy(policy_id: int, target_state: str, justification: str | None = None, db: AsyncSession = Depends(get_db), current_user_id: int = 1):
    res = await db.execute(select(models.Policy).where(models.Policy.id == policy_id))
    policy = res.scalar_one_or_none()
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")
    current = policy.lifecycle_state
    if not state_machine.can_transition(current, target_state):
        raise HTTPException(status_code=400, detail=f"Invalid transition {current} -> {target_state}")
    policy.lifecycle_state = target_state
    await db.commit()
    await db.refresh(policy)
    await write_audit(db, current_user_id, "policy.transition", str(policy_id), {"from": current, "to": target_state, "justification": justification})
    return policy


@router.post("/{policy_id}/version", response_model=PolicyOut)
async def new_version(policy_id: int, change_summary: str | None = None, db: AsyncSession = Depends(get_db), current_user_id: int = 1):
    res = await db.execute(select(models.Policy).where(models.Policy.id == policy_id))
    policy = res.scalar_one_or_none()
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")
    # bump version patch
    parts = policy.version.split(".")
    if len(parts) == 3 and all(p.isdigit() for p in parts):
        parts[2] = str(int(parts[2]) + 1)
    else:
        parts = ["1", "0", "1"]
    policy.version = ".".join(parts)
    kms = KeyManager()
    sig = kms.sign_text(policy.content)
    version = models.Version(
        policy_id=policy.id,
        version_number=policy.version,
        change_set={"summary": change_summary or "update"},
        created_by=current_user_id,
        signed_hash=sig["signature"],
        signature_metadata={"algorithm": sig["algorithm"]},
    )
    db.add(version)
    await db.commit()
    await db.refresh(policy)
    await write_audit(db, current_user_id, "policy.version", str(policy_id), {"version": policy.version})
    return policy