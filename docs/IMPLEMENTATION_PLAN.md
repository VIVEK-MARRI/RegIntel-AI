# Implementation Plan

## Milestone 0 - Baseline audit

- Inspect backend, frontend, database, tests, and deployment assets.
- Run frontend tests/build and backend tests.
- Record reproducible defects and environment blockers.

## Milestone 1 - Security and test isolation

- Isolate audit state in test environments.
- Prevent persisted host audit state from contaminating API tests.
- Align async fixture loop scope.

## Milestone 2 - Database and E2E reliability

- Align test schemas with versioned Document models.
- Inject a dedicated test database into E2E tests.
- Keep test database cleanup best-effort and non-destructive.

## Milestone 3 - Cross-platform reliability

- Normalize BM25 storage configuration across platforms.
- Preserve native `Path` handling for filesystem operations.

## Milestone 4 - Validation

- Run targeted regressions.
- Run frontend tests/build.
- Run backend suite serially and document remaining failures/blockers.

## Milestone 1 implementation status

1. Added server-side permission dependencies and RBAC mapping in production auth middleware.
2. Added organization claims and tenant-scoped document/retrieval paths.
3. Removed singleton ingestion session reuse and changed the dependency to request scope.
4. Added Redis-backed adapters for rate limiting, lockout and token revocation.
5. Added logout and refresh rotation behavior.
6. Added tenant migration and offline migration fixes.
7. Added targeted security, tenant, ingestion and migration regression coverage.

## Milestone 2 - Production document ingestion

- Added a database-backed ingestion job model and migration.
- Changed upload to validate, store, register, enqueue, and return HTTP 202.
- Added tenant-qualified original storage and organization-scoped duplicate checks.
- Added PDF, TXT, DOCX, HTML, CSV, and XLSX extraction routes.
- Added a separate database-backed polling worker with heartbeat/stale-job recovery.
- Added job status, retry, cancellation, and secure-original APIs.

## Milestone 3 - Evidence-grounded RAG

- Added canonical claim and verification structures to the intelligence response.
- Added temporal `as_of_date` request and document lifecycle metadata.
- Added tenant and temporal filters to dense retrieval.
- Added strict invalid source-filter handling.
- Added deterministic citation chunk validation against organization ownership.
- Removed fake zero-vector behavior for empty or whitespace-only embeddings.
- Added embedding batch dimension and finite-value validation.
- Added async executor offloading for synchronous embedding batch inference.
- Surfaced reranker degradation and removed invalid citations instead of silently trusting them.

## Milestone 4 - Multi-agent orchestration

- Added an independent Verification Agent with evidence and organization validation.
- Connected the default Research Agent to a canonical RAG-backed provider instead of an in-memory-only knowledge provider.
- Added organization context to agent API requests.
- Improved research-compliance and compliance-risk handoffs to preserve findings, evidence, obligations, and policy evaluations.
- Added supervisor routing for simple research versus full compliance/risk assessment.
- Added durable `agent_workflows` persistence and migration.

## Milestone 5 - Advanced regulatory intelligence

- Added durable organization-owned change, compliance, remediation, report and alert records.
- Added compliance assessments and tenant-scoped remediation/report/alert APIs.
- Added report draft/approval lifecycle and secure PDF/DOCX export.
- Added tenant metadata and retrieval filtering for change and alert APIs.
- Documented change intelligence, compliance gap, graph, reporting and monitoring architecture.
