from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from ..db import get_db
from .. import models
from ..schemas import ApprovalAction
from ..services.workflow_engine import get_template, compute_next_step
from ..services.audit import write_audit

router = APIRouter()


@router.post("/")
async def take_action(payload: ApprovalAction, db: AsyncSession = Depends(get_db), current_user_id: int = 1):
    if payload.action not in {"approve", "reject", "request_changes"}:
        raise HTTPException(status_code=400, detail="Invalid action")
    res = await db.execute(select(models.WorkflowInstance).where(models.WorkflowInstance.id == payload.workflow_id))
    wi = res.scalar_one_or_none()
    if not wi:
        raise HTTPException(status_code=404, detail="Workflow not found")
    tmpl = get_template("default_policy", wi.template_version)
    step = next((s for s in tmpl.steps if s.key == wi.current_step), None)
    if not step:
        raise HTTPException(status_code=400, detail="Invalid workflow step")
    approval = models.Approval(
        workflow_id=wi.id,
        approver_id=current_user_id,
        action=payload.action,
        comment=payload.comment,
        e_signature_metadata={"provided": bool(payload.e_signature)},
    )
    db.add(approval)
    wi.history = wi.history or []
    wi.history.append({
        "step_key": wi.current_step,
        "approver_id": current_user_id,
        "action": payload.action,
        "status": "completed" if payload.action == "approve" else payload.action,
    })
    if payload.action == "approve":
        approvals_in_step = [h for h in wi.history if h["step_key"] == wi.current_step and h["action"] == "approve"]
        if len(approvals_in_step) >= step.quorum:
            next_step = compute_next_step(wi.history, tmpl)
            wi.current_step = next_step
            if next_step != "completed":
                next_step_obj = next((s for s in tmpl.steps if s.key == next_step), None)
                wi.assignees = next_step_obj.approvers if next_step_obj else []
            else:
                wi.assignees = []
    await db.commit()
    await write_audit(db, current_user_id, "workflow.approval", str(wi.id), {"step": step.key, "action": payload.action})
    return {"workflow_id": wi.id, "current_step": wi.current_step, "assignees": wi.assignees}