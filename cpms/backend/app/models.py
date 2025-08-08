from datetime import datetime
from typing import Optional
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.dialects.postgresql import JSONB


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    full_name: Mapped[Optional[str]] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(50), index=True)
    org_unit: Mapped[Optional[str]] = mapped_column(String(100))
    location: Mapped[Optional[str]] = mapped_column(String(100))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class Policy(Base):
    __tablename__ = "policies"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(500), index=True)
    short_title: Mapped[Optional[str]] = mapped_column(String(200), index=True)
    scope: Mapped[Optional[str]] = mapped_column(String(200), index=True)
    classification: Mapped[str] = mapped_column(String(50), index=True)
    tags: Mapped[Optional[list]] = mapped_column(JSONB)
    version: Mapped[str] = mapped_column(String(50))
    lifecycle_state: Mapped[str] = mapped_column(String(100), index=True)
    effective_date: Mapped[Optional[datetime]] = mapped_column(DateTime)
    review_date: Mapped[Optional[datetime]] = mapped_column(DateTime, index=True)
    jurisdiction_list: Mapped[Optional[list]] = mapped_column(JSONB)
    related_docs: Mapped[Optional[list]] = mapped_column(JSONB)
    attachments: Mapped[Optional[list]] = mapped_column(JSONB)
    content: Mapped[str] = mapped_column(Text)
    author_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    change_summary: Mapped[Optional[str]] = mapped_column(Text)
    author: Mapped["User"] = relationship(foreign_keys=[author_id])


class Version(Base):
    __tablename__ = "versions"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    policy_id: Mapped[int] = mapped_column(ForeignKey("policies.id"), index=True)
    version_number: Mapped[str] = mapped_column(String(50), index=True)
    change_set: Mapped[dict] = mapped_column(JSONB)
    created_by: Mapped[int] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    signed_hash: Mapped[str] = mapped_column(String(128))
    signature_metadata: Mapped[dict] = mapped_column(JSONB)


class WorkflowInstance(Base):
    __tablename__ = "workflow_instances"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    policy_id: Mapped[int] = mapped_column(ForeignKey("policies.id"), index=True)
    current_step: Mapped[str] = mapped_column(String(100))
    assignees: Mapped[list] = mapped_column(JSONB)
    history: Mapped[list] = mapped_column(JSONB)
    deadline_ts: Mapped[Optional[datetime]] = mapped_column(DateTime)
    escalation_policy: Mapped[dict] = mapped_column(JSONB)
    template_version: Mapped[str] = mapped_column(String(50))


class Approval(Base):
    __tablename__ = "approvals"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    workflow_id: Mapped[int] = mapped_column(ForeignKey("workflow_instances.id"), index=True)
    approver_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    action: Mapped[str] = mapped_column(String(50))
    comment: Mapped[Optional[str]] = mapped_column(Text)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    e_signature_metadata: Mapped[dict] = mapped_column(JSONB)


class TrainingModule(Base):
    __tablename__ = "training_modules"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    policy_ids: Mapped[list] = mapped_column(JSONB)
    content_id: Mapped[str] = mapped_column(String(100))
    quiz_id: Mapped[Optional[str]] = mapped_column(String(100))
    passing_score: Mapped[int] = mapped_column(Integer, default=80)
    time_to_complete: Mapped[int] = mapped_column(Integer)  # minutes


class Attestation(Base):
    __tablename__ = "attestations"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    policy_id: Mapped[int] = mapped_column(ForeignKey("policies.id"), index=True)
    training_module_id: Mapped[Optional[int]] = mapped_column(ForeignKey("training_modules.id"), index=True)
    score: Mapped[Optional[int]] = mapped_column(Integer)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    device_info: Mapped[Optional[dict]] = mapped_column(JSONB)
    ip_address: Mapped[Optional[str]] = mapped_column(String(64))
    geolocation: Mapped[Optional[dict]] = mapped_column(JSONB)
    e_signature: Mapped[str] = mapped_column(String(256))


class AuditLog(Base):
    __tablename__ = "audit_logs"
    event_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    actor_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    action: Mapped[str] = mapped_column(String(100), index=True)
    target_id: Mapped[Optional[str]] = mapped_column(String(100), index=True)
    details: Mapped[dict] = mapped_column(JSONB)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
    signed_hash: Mapped[str] = mapped_column(String(128))


class ComplianceMapping(Base):
    __tablename__ = "compliance_mappings"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    policy_id: Mapped[int] = mapped_column(ForeignKey("policies.id"), index=True)
    control_id: Mapped[str] = mapped_column(String(100), index=True)
    compliance_status: Mapped[str] = mapped_column(String(50), index=True)
    evidence_links: Mapped[list] = mapped_column(JSONB)


class JurisdictionProfile(Base):
    __tablename__ = "jurisdiction_profiles"
    jurisdiction_code: Mapped[str] = mapped_column(String(50), primary_key=True)
    legal_requirements: Mapped[list] = mapped_column(JSONB)
    retention_min: Mapped[int] = mapped_column(Integer)
    retention_max: Mapped[int] = mapped_column(Integer)
    signature_requirements: Mapped[dict] = mapped_column(JSONB)