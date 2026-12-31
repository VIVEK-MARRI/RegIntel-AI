import asyncio
import logging
import socket
from datetime import datetime, timezone

from app.core.database import async_session_factory
from app.models.ingestion_job import IngestionJobStatus
from app.repositories.ingestion_job import IngestionJobRepository
from app.services.ingestion import build_default_auto_ingestion_service
from app.core.config import settings


logger = logging.getLogger(__name__)


async def run_ingestion_worker(
    poll_interval_seconds: float = settings.INGESTION_WORKER_POLL_SECONDS,
) -> None:
    worker_identity = f"{socket.gethostname()}:{asyncio.get_running_loop().time()}"
    logger.info("Starting ingestion worker %s", worker_identity)
    while True:
        async with async_session_factory() as session:
            repo = IngestionJobRepository(session)
            job = await repo.claim_next(worker_identity)
            if job is None:
                await asyncio.sleep(poll_interval_seconds)
                continue
            job_id = job.id
            document_id = job.document_id

        async with async_session_factory() as session:
            repo = IngestionJobRepository(session)
            job = await repo.get(job_id)
            if job is None:
                continue
            try:
                await repo.update(
                    job,
                    status=IngestionJobStatus.PROCESSING,
                    progress=10,
                )
                service = build_default_auto_ingestion_service(
                    db_session=session,
                )
                result = await service.ingest_upload(str(document_id))
                await session.refresh(job)
                if result.ingestion_status.value == "completed":
                    await repo.update(
                        job,
                        status=IngestionJobStatus.COMPLETED,
                        progress=100,
                    )
                else:
                    await repo.update(
                        job,
                        status=IngestionJobStatus.FAILED,
                        progress=job.progress_percentage,
                        error_code="INGESTION_FAILED",
                        error_description=result.failure_reason or "Ingestion pipeline failed",
                    )
                    if job.attempt_count >= job.max_attempts:
                        job.retry_available = False
                        await session.commit()
            except Exception as exc:
                logger.exception("Ingestion job %s failed", job_id)
                await repo.update(
                    job,
                    status=IngestionJobStatus.FAILED,
                    progress=job.progress_percentage,
                    error_code="WORKER_EXCEPTION",
                    error_description=str(exc),
                )


if __name__ == "__main__":
    asyncio.run(run_ingestion_worker())
