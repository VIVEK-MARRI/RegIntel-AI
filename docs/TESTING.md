# Document Ingestion Testing

Run focused ingestion and document tests:

```bash
python -m pytest tests/test_document_api.py tests/test_ingestion_pipeline.py tests/test_storage_service.py -q
```

Run migration checks:

```bash
python -m alembic heads
python -m alembic upgrade head
```

Tests cover tenant document lookup, upload validation, parser page persistence, chunk persistence, embedding persistence, secure storage paths, and the asynchronous HTTP 202 contract.
