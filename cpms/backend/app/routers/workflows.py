from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from ..db import get_db
from .. import models
from ..schemas import WorkflowStart
from ..services.workflow_engine import get_template, compute_next_step
from ..services.audit import write_audit

router = APIRouter()


@router.post("/start")
async def start_workflow(payload: WorkflowStart, db: AsyncSession = Depends(get_db), current_user_id: int = 1):
    res = await db.execute(select(models.Policy).where(models.Policy.id == payload.policy_id))
    policy = res.scalar_one_or_none()
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")
    tmpl = get_template(payload.template_key, payload.template_version)
    wi = models.WorkflowInstance(
        policy_id=policy.id,
        current_step=tmpl.steps[0].key,
        assignees=tmpl.steps[0].approvers,
        history=[],
        escalation_policy={"timeout_days": 7},
        template_version=tmpl.version,
    )
    db.add(wi)
    await db.commit()
    await db.refresh(wi)
    await write_audit(db, current_user_id, "workflow.start", str(wi.id), {"policy_id": policy.id})
    return {"workflow_id": wi.id, "current_step": wi.current_step, "assignees": wi.assignees}


@router.get("/{workflow_id}")
async def get_workflow(workflow_id: int, db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(models.WorkflowInstance).where(models.WorkflowInstance.id == workflow_id))
    wi = res.scalar_one_or_none()
    if not wi:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return wi