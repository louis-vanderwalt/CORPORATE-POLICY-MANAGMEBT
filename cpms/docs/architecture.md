# Architecture Overview

- Backend: FastAPI (Python 3.11), SQLAlchemy 2.x (async), PostgreSQL 15, Alembic migrations
- Frontend: React (Vite)
- Auth: stubbed users; ready for OIDC/SAML2 integration; MFA to be configured per jurisdiction
- Storage: local filesystem (demo) with S3-compatible interface pluggable
- KMS: pluggable KeyManager (local HMAC demo); stubs for AWS KMS / Azure Key Vault / HashiCorp Vault

## Data model
See `docs/data_model.sql` and `backend/app/models.py`.

## Security & Compliance (Non-functional)
- TLS 1.2+ termination (via ingress/proxy)
- Data at rest: PostgreSQL volume encryption; application-level cryptographic signing for critical events
- Audit logging: append-only (DB trigger), signed metadata, export to SIEM (webhook/stream not shown)
- RBAC/ABAC: roles + policy/org unit/jurisdiction checks (service hooks)
- Backups & DR: PostgreSQL volume snapshots; periodic restore tests scripted (see `ops/` placeholder)
- Multi-tenant: scope by `scope` field and row-level filters (future: RLS)

## Workflow engine
Declarative templates (`app/services/workflow_engine.py`), parallel/serial steps, quorum enforcement; escalate by deadlines and reminders (cron/worker to be added).

## Evidence bundle
`/api/evidence/bundle` returns ZIP containing policy, versions (with signed hashes), audit logs, attestations.