# Document Ingestion Architecture

## Lifecycle

1. Authenticate and authorize the organization.
2. Validate filename, declared MIME type, magic bytes, file size, page count, and format corruption.
3. Calculate the SHA-256 checksum and check duplicates within the organization.
4. Store the original under a tenant-qualified unique storage identifier.
5. Create the document and a durable `ingestion_jobs` row in the same database session.
6. Return HTTP 202 with document and job identifiers.
7. A separate ingestion worker claims stale or queued jobs.
8. The worker validates, parses, chunks, embeds, indexes, and validates persisted output.
9. The document becomes `INDEXED` only after the pipeline succeeds.

## Worker

The worker is an independent process started with:

```bash
python -m app.services.ingestion_worker
```

It claims one job at a time, uses a separate database session, sends heartbeats, recovers stale jobs after the configured threshold, and retries failed jobs up to `INGESTION_MAX_ATTEMPTS`.

## Formats

- PDF: PyMuPDF native text extraction, encrypted/corrupt-page validation, and page-level extraction.
- TXT: encoding-aware UTF-8/UTF-16/Windows-1252/Latin-1 handling.
- DOCX: ZIP/XML paragraph and heading text extraction.
- HTML: script-free text extraction with HTML parser.
- CSV: row and column content extraction.
- XLSX: openpyxl workbook and sheet extraction.

OCR remains capability-gated and is not falsely advertised until a configured Tesseract/PaddleOCR runtime is integrated.

## Storage

Local storage is supported for development and tests. Production deployments must replace or configure the storage provider with durable object storage and do not expose public object URLs. Downloads are served by an organization-scoped authenticated endpoint.
