from typing import Dict, Any, List
from dataclasses import dataclass


@dataclass
class Step:
    key: str
    approvers: List[Dict[str, Any]]  # role or user_id
    quorum: int = 1
    mode: str = "serial"  # or "parallel"


@dataclass
class WorkflowTemplate:
    key: str
    version: str
    steps: List[Step]
    fast_track: bool = False


TEMPLATES: Dict[str, WorkflowTemplate] = {}


def register_default_templates() -> None:
    global TEMPLATES
    # Demo template: Author -> QA Review (parallel Legal+QA) -> Final Approver (2-person quorum)
    TEMPLATES["default_policy"] = WorkflowTemplate(
        key="default_policy",
        version="v1",
        steps=[
            Step(key="author_submit", approvers=[{"role": "author"}], quorum=1, mode="serial"),
            Step(key="legal_qa_review", approvers=[{"role": "legal"}, {"role": "qa"}], quorum=2, mode="parallel"),
            Step(key="final_approver", approvers=[{"role": "final_approver"}, {"role": "quality_head"}], quorum=2, mode="serial"),
        ],
        fast_track=False,
    )


def get_template(template_key: str, version: str = "v1") -> WorkflowTemplate:
    tmpl = TEMPLATES.get(template_key)
    if not tmpl:
        register_default_templates()
        tmpl = TEMPLATES[template_key]
    return tmpl


def compute_next_step(history: List[Dict[str, Any]], template: WorkflowTemplate) -> str:
    # Determine next step based on approvals history
    completed_steps = {h["step_key"] for h in history if h.get("status") == "completed"}
    for step in template.steps:
        if step.key not in completed_steps:
            return step.key
    return "completed"