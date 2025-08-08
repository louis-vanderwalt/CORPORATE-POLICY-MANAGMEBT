from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, constr


class UserCreate(BaseModel):
    email: str
    full_name: Optional[str]
    role: str
    org_unit: Optional[str]
    location: Optional[str]


class UserOut(BaseModel):
    id: int
    email: str
    full_name: Optional[str]
    role: str
    org_unit: Optional[str]
    location: Optional[str]

    class Config:
        orm_mode = True


class PolicyCreate(BaseModel):
    title: str
    short_title: Optional[str]
    scope: Optional[str]
    classification: constr(regex=r"^(public|confidential|regulatory)$") = "confidential"
    tags: Optional[List[str]] = None
    jurisdiction_list: Optional[List[str]] = None
    related_docs: Optional[List[str]] = None
    attachments: Optional[List[dict]] = None
    content: str
    change_summary: Optional[str] = None


class PolicyOut(BaseModel):
    id: int
    title: str
    short_title: Optional[str]
    scope: Optional[str]
    classification: str
    tags: Optional[List[str]]
    version: str
    lifecycle_state: str
    effective_date: Optional[datetime]
    review_date: Optional[datetime]
    jurisdiction_list: Optional[List[str]]
    related_docs: Optional[List[str]]
    attachments: Optional[List[dict]]
    content: str
    author_id: int
    created_at: datetime
    updated_at: datetime
    change_summary: Optional[str]

    class Config:
        orm_mode = True


class WorkflowStart(BaseModel):
    policy_id: int
    template_key: str
    template_version: Optional[str] = "v1"


class ApprovalAction(BaseModel):
    workflow_id: int
    action: str  # approve/reject/request_changes
    comment: Optional[str]
    e_signature: Optional[str]


class TrainingAssign(BaseModel):
    policy_id: int
    user_ids: List[int]
    training_module_id: int


class AttestationCreate(BaseModel):
    user_id: int
    policy_id: int
    training_module_id: Optional[int]
    score: Optional[int]
    device_info: Optional[dict]
    ip_address: Optional[str]
    geolocation: Optional[dict]
    e_signature: str


class EvidenceBundleRequest(BaseModel):
    policy_id: int
    include_training: bool = True
    include_audit: bool = True