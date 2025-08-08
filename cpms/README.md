# Corporate Policy Management System (CPMS)

FastAPI + PostgreSQL backend, minimal React UI, and compliance features for the full policy lifecycle with ALCOA+ and GxP-ready controls.

## Quick start (Docker)

- docker compose up --build
- Visit API: http://localhost:8000/docs
- Visit UI: http://localhost:8080

Run migrations (inside backend container): use Alembic or run your own tooling. For demo, models are created by migrations provided.

## Features
- Policy lifecycle state machine (Draft → … → Retired/Archived)
- Declarative workflow engine with quorum and parallel/serial steps
- Electronic signature metadata, KMS-backed signing (local HMAC demo)
- Append-only audit log with DB trigger, exportable evidence bundles
- Training assignment, quiz/attestation records
- Jurisdiction profiles (US FDA, EU EMA templates in docs)
- RBAC roles (stub), ABAC hooks (org unit, location)

## Tests
```
cd backend
pytest -q
```

See docs/ for architecture, data model, compliance evidence, and validation plan.