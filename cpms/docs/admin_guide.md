# Admin Guide

## Deployment
- Docker Compose (dev): `docker compose up --build`
- Kubernetes: use manifests in `k8s/` (configure secrets: DATABASE_URL, KMS settings)

## Identity (SSO)
- Integrate OIDC/SAML via reverse proxy or FastAPI OIDC middleware; map IdP groups → roles
- Enforce MFA per IdP/jurisdiction

## Data retention & legal hold
- Configure `JurisdictionProfile.retention_min/max` per code; implement scheduled jobs to flag records past retention; apply legal-hold flag to prevent deletion

## Backups & DR
- Schedule daily PostgreSQL backups; test restores monthly
- Define RPO=24h, RTO=4h (example)

## Audit streaming to SIEM
- Add outbox pattern forwarding of `audit_logs` to SIEM via Kafka/HTTP; ensure WORM in destination