# Project Plan

## Epics
- Core data model & API
- Workflow engine & approvals
- Training & attestation
- Audit & evidence bundles
- AuthN/SSO & RBAC/ABAC
- Reporting & dashboards
- Integrations (SIEM, HRIS/LMS, S3)
- Compliance documentation & validation

## Sprint 1 (this delivery)
- Core models, migrations, minimal API
- Demo workflow template & quorum
- ALCOA+ ingestion flow (signed hashes & audit)
- Training assignment & attestation
- Evidence bundle endpoint
- US/EU jurisdiction samples

## Sprint 2 (v1 hardening)
- OIDC login & MFA hooks
- RBAC middleware & ABAC checks
- S3 storage (object-lock) and evidence pack upload
- Reporting endpoints + basic dashboard UI
- Backup/restore scripts; SIEM stream
- More unit/integration/E2E tests

## v2 (enterprise)
- Multi-tenant isolation (RLS)
- Advanced workflow designer UI
- GraphQL API
- SCIM provisioning, HRIS/LMS connectors
- Full accessibility (WCAG AA) pass