# Validation Plan (IQ/OQ/PQ)

- Installation Qualification (IQ)
  - Verify Docker images versions, PostgreSQL 15, FastAPI version
  - Apply Alembic migration `0001_initial` successfully
- Operational Qualification (OQ)
  - Create policy → version generated with signed hash
  - Start workflow → approvals → state transitions enforced
  - Publish → assign training → attestation → evidence bundle generation
  - Attempt to update/delete audit log → expect failure (trigger)
- Performance Qualification (PQ)
  - Load 10k policies and 100k versions (script) → list endpoints respond <1s p95 with proper indexes
  - Backup/restore test: take snapshot, restore, verify counts and recent hashes

Evidence: test reports (`backend/tests`), CI logs, migration logs, and exported audit bundle for a sample policy.