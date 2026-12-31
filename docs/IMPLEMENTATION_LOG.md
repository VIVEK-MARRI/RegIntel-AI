# Implementation Log

## 2026-12-31

### Milestone 5 advanced regulatory intelligence

- Added durable `regulatory_change_records`, `compliance_assessments`, `remediation_actions`, `regulatory_intelligence_reports`, and `regulatory_alerts`.
- Added migration `f9c2d1e7a802`.
- Added organization-scoped compliance assessment, remediation, report and alert endpoints.
- Added remediation and alert lifecycle status updates.
- Added report approval history and PDF/DOCX export.
- Tenant-tagged change detection and existing alert creation/listing.
- Documented the advanced regulatory intelligence audit and core feature architecture.

### Validation

- Python compileall: passing.
- Alembic migration head: `f9c2d1e7a802`.
- Change and alert tenant-regression suites: 100 passing.

### Milestone 4 multi-agent improvements

- Added a dedicated Verification Agent for evidence, citation, and tenant-aware claim validation.
- Added typed verification and agent artifact schemas.
- Replaced the default research knowledge provider with a canonical RAG-backed retrieval adapter.
- Enforced organization context on agent API execution and research retrieval.
- Improved compliance handoffs to preserve research findings and citations.
- Improved risk handoffs to preserve complete compliance gaps, obligations, and policy evaluations.
- Added conditional supervisor routing for research-only versus full assessment workflows.
- Added durable `agent_workflows` persistence and migration `e8b5c4d2f901`.
- Updated agent architecture and tool-security documentation.

### Milestone 3 RAG improvements

- Added `effective_date`, `expiry_date`, `amendment_date`, `repeal_date`, `supersession_date`, and `jurisdiction` document metadata fields.
- Added migration `d7f4a2c8e991` for temporal regulatory metadata.
- Added `as_of_date` to intelligence and dense/hybrid retrieval contracts.
- Added tenant organization scope to semantic search.
- Added strict source-filter handling and removed broad fallback for invalid or unsupported filters.
- Removed fake zero-vector embedding behavior and reject empty text/batches.
- Added vector dimension, NaN, and infinity validation.
- Added asynchronous thread offloading for embedding batch inference.
- Added tenant-validated citation chunk checks and invalid-citation removal.
- Added claim-level, overall verification, temporal applicability, conflict, warning, and abstention fields.
- Documented RAG architecture, retrieval, embedding, temporal, citation, and evaluation design.

### Validation

- Python compileall: passing.
- Alembic migration head: `d7f4a2c8e991`.
- RAG and embedding suite: 181 passing.

### Production document ingestion

- Added durable `ingestion_jobs` persistence with status, attempts, heartbeats, retry, cancellation, and worker identity.
- Changed upload to return HTTP 202 after validation, storage, document registration, and job creation.
- Added tenant-qualified storage paths and tenant-scoped checksum duplicate checks.
- Added DOCX, HTML, CSV, and XLSX extraction in addition to PDF and TXT.
- Added secure organization-scoped original document download.
- Added a separate polling ingestion worker and stale-job claim recovery.
- Updated targeted ingestion tests for the asynchronous upload contract.

### Validation

- Python compileall: passing.
- Alembic migration head: `b6e4d9a8c321`.
- Targeted document, ingestion pipeline, and storage suite: 18 passing.

## 2026-12-30

### Audit state isolation

- Set `ENV=test` in backend test setup.
- Made the default audit service use an in-memory store for test environments.
- Added explicit audit-service isolation to API test clients.
- Improved the audit integrity API test to include the server detail in failures.

### Async test reliability

- Changed pytest async fixture loop scope from session to function.
- Converted analytics SQLite engines from session scope to function scope.
- Removed duplicate custom event-loop fixtures.

### Database test reliability

- Added test-schema alignment for document versioning columns.
- Added a dedicated test-database session override for E2E clients.
- Added fresh-file cleanup for the E2E SQLite file.
- Made PostgreSQL test database termination/drop best-effort.

### Cross-platform path fix

- Changed the BM25 default storage directory to return a POSIX-style contract.

## Validation

- Frontend: 25 test files, 419 tests passing.
- Frontend production build: passing.
- BM25 path regression: passing.
- Audit chain API regression: passing.
- Data integrity audit tests: 24 passing.
- Analytics fixture target: passing.
- E2E document ingestion: 1 targeted test passing, including teardown.

## Milestone 1

### Authentication and authorization

- Added an access-principal permission dependency factory.
- Added production middleware permission checks for admin, security, document, retrieval, agent, workflow and research route families.
- Preserved `organization_id` in access and refresh JWT claims.
- Added logout and refresh/JTI revocation.
- Replaced process-only login lockout and refresh revocation helpers with a shared-state store adapter.
- Added Redis-backed sliding-window rate limiting and Redis-backed security state.

### Tenant isolation

- Added `organization_id` to `Document`, `DocumentBase`, admin users and JWT principals.
- Scoped document repository lookup, checksum lookup and listing.
- Scoped dense and hybrid retrieval by organization.
- Added `5d3f8a1c2b90` tenant migration.
- Fixed offline SQL generation defects in existing migrations.

### Async session reliability

- Changed ingestion dependency construction to accept the request `AsyncSession`.
- Removed singleton ingestion session reuse.
- Updated ingestion test fixtures to supply function-scoped database sessions.

### Configuration and validation

- Added `REDIS_URL` configuration.
- Added production mock-LLM restrictions and wildcard-CORS rejection.
- Added migration head validation and offline SQL validation.

## Validation

- Focused security/document/retrieval suite: 80 passed.
- Security API suite: 25 passed.
- Security screening suite: 10 passed.
- Ingestion API suite: 50 passed.
- Ingestion pipeline suite: 5 passed.
- E2E pipeline suite: 9 passed.
- Frontend suite: 419/419 passed.
- Frontend production build: passed.
- Alembic: single migration head `5d3f8a1c2b90`; offline SQL generation completed through tenant migration.
