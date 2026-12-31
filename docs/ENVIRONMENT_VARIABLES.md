# Environment Variables

| Variable | Default | Purpose |
|---|---:|---|
| `STORAGE_ROOT` | `storage` | Local object-storage root for development/tests |
| `MAX_UPLOAD_SIZE_BYTES` | `104857600` | Maximum accepted upload size |
| `INGESTION_MAX_ATTEMPTS` | `3` | Maximum worker attempts |
| `INGESTION_WORKER_POLL_SECONDS` | `2` | Worker queue polling interval |
| `INGESTION_JOB_STALE_SECONDS` | `600` | Heartbeat threshold for stale-job recovery |
| `REDIS_URL` | empty | Distributed application state; not required for database job claiming |
