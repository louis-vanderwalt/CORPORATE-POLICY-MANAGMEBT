# API Overview

OpenAPI UI: `/docs`

Key endpoints:
- POST `/api/users/`
- POST `/api/policies/` → create policy; auto-creates Version with signed hash
- POST `/api/policies/{id}/transition/{target}` → validate state machine
- POST `/api/policies/{id}/version` → create new version and signed hash
- POST `/api/workflows/start` → start workflow
- POST `/api/approvals/` → take action with quorum enforcement
- POST `/api/training/assign`, POST `/api/training/attest`
- POST `/api/evidence/bundle` → returns ZIP
- GET `/api/audit/` → list recent audit logs