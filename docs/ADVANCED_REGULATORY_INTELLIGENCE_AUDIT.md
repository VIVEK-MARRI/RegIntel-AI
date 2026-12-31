# Advanced Regulatory Intelligence Audit

## Existing reusable components

- Monitoring: approved-source adapter registry, discovery, version tracking, scheduler and source health.
- Change detection: deterministic section/clause diffing and change classification.
- Compliance risk: factor extraction, risk scoring and compliance-gap analysis.
- Impact analysis: change-to-impact report generation.
- Knowledge graph: PostgreSQL-backed graph entities and relationships.
- Alerts: in-app, email and webhook alert abstractions with JSONL persistence.
- Reports: answer/intelligence services, document exports, review and audit services.
- Agents: research, compliance, risk and verification workflows.

## Identified gaps

1. Monitoring discovery and alert stores are process/JSONL-backed rather than tenant-owned SQL records.
2. Change detection records are not organization-scoped and do not expose stable change/report/remediation relationships.
3. Organizational policies and controls are not separately modeled.
4. Knowledge graph relationships need stronger tenant ownership and provenance fields.
5. Reports and exports do not yet have a unified persisted version/approval model.
6. Remediation and alert lifecycle records need durable organization-owned status and audit fields.
7. Source adapters require approved official allowlists and must not use uncontrolled scraping.

## Implementation requirements

- Add durable organization-owned models for regulatory changes, compliance assessments, remediations, reports and alerts.
- Preserve immutable document versions and exact change references.
- Reuse change detection, document ingestion, agents, verification and knowledge graph services.
- Scope every enterprise record and API operation by organization.
- Add report draft/pending/approved/rejected/published lifecycle.
- Add remediation and alert lifecycle management.
- Add schedule and event records for durable monitoring.
- Keep external sources connector-based and allowlist-controlled.
