# Document Ingestion Audit

## Audit scope

The audit covered the document upload API, document and page models, storage provider, parser, chunking, embedding, indexing, ingestion run registry, and React upload flow.

## Current findings

### 1. HTTP upload performs ingestion synchronously

- **Affected:** `app/api/v1/documents.py`, `app/services/ingestion/__init__.py`
- **Root cause:** `POST /api/v1/documents/upload` calls `ingest_upload(...)` and waits for parsing, chunking, embedding, and indexing.
- **Risk:** Long requests, worker/process coupling, timeout failures, and misleading processing responses.
- **Requirement:** Upload stores the file and creates a durable queued job; it returns HTTP 202 without running the pipeline.

### 2. Ingestion run state is process-local

- **Affected:** `app/services/ingestion/__init__.py`
- **Root cause:** `InMemoryIngestionStore` and optional JSONL persistence own run state.
- **Risk:** State is lost or split across application workers and cannot support retries or stale-job recovery.
- **Requirement:** Persist jobs and status in PostgreSQL/SQLite, with database-backed claiming and heartbeat fields.

### 3. Upload support is narrower than advertised

- **Affected:** `app/api/v1/documents.py`
- **Root cause:** PDF and TXT only are accepted, while parser code is PDF-specific.
- **Requirement:** Add format-specific parsers and advertise only supported formats.

### 4. Storage is local-only

- **Affected:** `app/services/storage_provider.py`, `app/services/storage_service.py`
- **Root cause:** Uploads are written under a container-local filesystem root.
- **Risk:** Files disappear or differ across application/worker restarts.
- **Requirement:** Durable object-storage adapter and tenant-qualified unique storage identifiers.

### 5. Duplicate detection is global

- **Affected:** `app/models/document.py`, `app/repositories/document.py`
- **Root cause:** `checksum` is globally unique and storage duplicate lookup is not organization-scoped.
- **Risk:** One tenant cannot ingest the same SHA-256 as another tenant.
- **Requirement:** Duplicate checks must include organization scope, while exact checksum uniqueness remains tenant-local.

### 6. Background processing lacks parser/worker isolation

- **Affected:** `app/services/parser_service.py`, `app/services/ingestion/__init__.py`
- **Root cause:** PDF parsing is embedded in one service and worker execution has no durable job model.
- **Requirement:** Parser registry, worker entry point, job heartbeats, retries, stale-job recovery, and idempotent stages.

### 7. Tenant scope is incomplete on document-detail surfaces

- **Affected:** `app/api/v1/documents.py`
- **Root cause:** Some detail, page, structure, hierarchy, and chunk routes do not consistently pass organization scope.
- **Requirement:** Resolve and authorize every document before exposing child records.

## Implementation requirements

- Return HTTP 202 for upload.
- Persist an ingestion job with organization, document, stage, attempt, heartbeat, error, and idempotency fields.
- Validate extension, MIME, magic bytes, size, checksum, and format-specific corruption.
- Store originals under tenant-qualified unique identifiers.
- Provide real PDF/TXT/DOCX/HTML/CSV/XLSX parsers where dependencies are available.
- Use native PDF text and flag scanned pages for OCR.
- Preserve page, table, heading, and source-location information.
- Process jobs with a separate polling worker and per-job database sessions.
- Mark documents indexed only after chunk persistence and embedding/index validation succeed.
- Add tenant-scoped job, status, retry, cancellation, and secure retrieval APIs.
