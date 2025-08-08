# Compliance Evidence (ALCOA+ / GxP / eSign)

This document summarizes how CPMS implements data integrity and GxP-ready controls, with authoritative references.

## ALCOA+
- Attributable: All writes record `actor_id`, device/IP (attestations), and are logged in `audit_logs` (append-only). Electronic signatures capture signer metadata.
- Legible: Store original Markdown/text content and rendered JSON; attachments preserved; ZIP evidence bundle includes human-readable JSON.
- Contemporaneous: Server-side timestamps (`timestamp` columns, UTC); critical actions are logged at time of execution; no backdating UI.
- Original: Each policy version stores a cryptographic signed hash of content (`versions.signed_hash`).
- Accurate: Pydantic validation, lifecycle state machine validation, mandatory fields, indexes; reconciliation scripts can compare stored hashes.
- Complete & Consistent: Required sections enforced by templates; workflow templates enforce required approvers for regulated documents.
- Enduring: PostgreSQL with backups + WORM option via S3 object-lock (design); append-only audit logs enforced by DB trigger.
- Available: Role-based access and search; evidence bundle export; backup/restore plan.

## Electronic signatures
- Captured metadata: signer_id, timestamp, IP/device (attestation), reason/comment, and cryptographic signature (via KeyManager). Strength configurable per jurisdiction profile.

## Authoritative references
- FDA 21 CFR Part 11 (Electronic Records; Electronic Signatures) — Federal Register final rule, 62 FR 13430 (1997). Link: `https://www.govinfo.gov/content/pkg/FR-1997-03-20/html/97-6833.htm`.
- MHRA GxP Data Integrity Guidance (2018, updated 2021). Link: `https://www.gov.uk/government/publications/guidance-on-gxp-data-integrity`.
- PIC/S PI 041-1 Good Practices for Data Management and Integrity in Regulated GMP/GDP Environments (2021). Link: `https://picscheme.org/docview/4234`.
- EU eIDAS Regulation (EU) No 910/2014 (consolidated). Link: `https://eur-lex.europa.eu/eli/reg/2014/910/oj`.
- EU GMP Annex 11: Computerised Systems. Link: `https://health.ec.europa.eu/system/files/2016-11/annex11_01-2011_en_0.pdf`.
- ICH Q10 Pharmaceutical Quality System (Step 5). Link: `https://www.ema.europa.eu/en/ich-q10-pharmaceutical-quality-system-scientific-guideline`.
- CIS Critical Security Controls v8.1. Link: `https://www.cisecurity.org/insights/white-papers/cis-critical-security-controls-v8-1`.
- NIST SP 800-53 Rev. 5 AU controls (audit logging). Reference: `https://csf.tools/reference/nist-sp-800-53/r5/au/au-2/` and ED AU standard (2024): `https://www.ed.gov/sites/ed/files/fund/contract/about/acs/2024-au-audit-and-accountability-standard.pdf`.
- ISO 9001 (documented information control). Summary ref: `https://www.thecoresolution.com/clause-7-5-iso-90012015-explained`.

## Mapping table (excerpt)
- ALCOA+ Attributable → AuditLog (append-only, signed), Approvals.e_signature_metadata, Attestation fields
- Part 11 §11.10(e) audit trails → `audit_logs` with timestamps and identities; 
- Annex 11 §9 Audit Trails → same; review procedures
- eIDAS assurance levels → `JurisdictionProfile.signature_requirements`