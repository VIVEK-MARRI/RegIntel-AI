# Engineering Audit

## Baseline

- Repository: `VIVEK-MARRI/RegIntel-AI`
- Frontend baseline: 25 test files and 419 tests passing.
- Frontend production build: successful.
- Backend baseline initially found:
  - Audit API integrity could be polluted by persisted host audit data.
  - Async pytest fixtures could outlive their event loop on Windows.
  - Analytics fixtures mixed session- and function-scoped async engines.
  - BM25 default storage paths rendered with Windows backslashes.
  - E2E test setup could run against a stale/incomplete database schema.
- Missing backend test runner in the repository virtualenv was restored locally for validation.

## Architecture findings

- FastAPI has a broad service layer, SQLAlchemy/Alembic foundation, hybrid retrieval, agent orchestration, and React frontend surfaces.
- Production middleware provides JWT enforcement, security headers, tracing, rate limiting, and audit logging.
- Audit persistence is JSON-backed and must remain isolated from test environments.
- Async and database fixtures require consistent loop scope and dedicated test databases.
- Windows-style paths must not leak into API/config contracts.

## Prioritized risks

1. Test/runtime state isolation.
2. Audit-chain integrity and persistence.
3. Database migration drift.
4. Async fixture lifecycle on Windows.
5. Cross-platform path normalization.

## Milestone 1 findings

### Authentication and authorization

- JWT verification validates signature, issuer, audience, expiry and access-token use.
- Protected security routes use an access-principal dependency.
- Production middleware now maps route families to required RBAC permissions.
- Refresh tokens are rotated and the old refresh JTI is revoked.
- Access and refresh revocation use a shared-state adapter backed by Redis when `REDIS_URL` is configured.
- Account lockout state uses the same shared-state adapter.
- In-memory adapters remain for local development and tests, not as a multi-worker security guarantee.

### Tenant isolation

- Document records now carry `organization_id`.
- Document repository reads, duplicate checks and listings can be organization-scoped.
- Dense and hybrid retrieval accept `organization_id` and filter joined document rows.
- JWT principals preserve `organization_id` across issue and refresh.
- A document upload/register route assigns tenant scope from the authenticated principal instead of trusting request data.

### Async session reliability

- The ingestion dependency now creates a pipeline with the request-scoped `AsyncSession`.
- Shared singleton ingestion session usage was removed.
- Test fixtures now use function-scoped async sessions and a session supplied to ingestion services.

### Durable and configuration state

- Redis is optional for local development and available for distributed rate limits, lockout and revocation.
- Production mode rejects mock LLM configuration unless explicitly enabled as demo mode.
- Production mode rejects wildcard CORS origins.

## Remaining risks

- PostgreSQL-backed user, role and settings storage is not yet implemented; some administration state remains JSON-backed.
- Redis is not a hard startup requirement in every deployment mode.
- Cross-tenant filtering must be applied consistently to every report, conversation, agent and background-job repository.
- A database migration must be applied in production before tenant-scoped document queries are used.
