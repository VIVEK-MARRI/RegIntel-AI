from datetime import datetime, timedelta, timezone
from typing import Optional
from uuid import UUID
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.ingestion_job import IngestionJob, IngestionJobStatus
from app.core.config import settings


class IngestionJobRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, job: IngestionJob) -> IngestionJob:
        self.session.add(job)
        await self.session.flush()
        return job

    async def get(self, job_id: UUID, organization_id: Optional[str] = None) -> Optional[IngestionJob]:
        query = select(IngestionJob).where(IngestionJob.id == job_id)
        if organization_id:
            query = query.where(IngestionJob.organization_id == organization_id)
        return (await self.session.execute(query)).scalars().first()

    async def get_by_document(self, document_id: UUID, organization_id: Optional[str] = None) -> Optional[IngestionJob]:
        query = select(IngestionJob).where(IngestionJob.document_id == document_id)
        if organization_id:
            query = query.where(IngestionJob.organization_id == organization_id)
        query = query.order_by(IngestionJob.created_at.desc())
        return (await self.session.execute(query)).scalars().first()

    async def claim_next(self, worker_identity: str) -> Optional[IngestionJob]:
        stale_before = datetime.now(timezone.utc) - timedelta(
            seconds=settings.INGESTION_JOB_STALE_SECONDS
        )
        query = (
            select(IngestionJob)
            .where(
                (IngestionJob.status == IngestionJobStatus.QUEUED)
                | (
                    (IngestionJob.status.in_([
                        IngestionJobStatus.VALIDATING,
                        IngestionJobStatus.STORING,
                        IngestionJobStatus.PROCESSING,
                        IngestionJobStatus.EXTRACTING,
                        IngestionJobStatus.OCR,
                        IngestionJobStatus.NORMALIZING,
                        IngestionJobStatus.CHUNKING,
                        IngestionJobStatus.EMBEDDING,
                        IngestionJobStatus.INDEXING,
                        IngestionJobStatus.VALIDATING_OUTPUT,
                    ]))
                    & ((IngestionJob.heartbeat_at.is_(None)) | (IngestionJob.heartbeat_at < stale_before))
                )
            )
            .order_by(IngestionJob.created_at.asc())
            .limit(1)
        )
        job = (await self.session.execute(query)).scalars().first()
        if job is None:
            return None
        job.status = IngestionJobStatus.VALIDATING
        job.worker_identity = worker_identity
        job.attempt_count += 1
        job.started_at = job.started_at or datetime.now(timezone.utc)
        job.heartbeat_at = datetime.now(timezone.utc)
        await self.session.commit()
        return job

    async def update(
        self,
        job: IngestionJob,
        *,
        status: IngestionJobStatus,
        progress: Optional[int] = None,
        error_code: Optional[str] = None,
        error_description: Optional[str] = None,
    ) -> IngestionJob:
        job.status = status
        job.heartbeat_at = datetime.now(timezone.utc)
        if progress is not None:
            job.progress_percentage = max(job.progress_percentage, min(progress, 100))
        if error_code is not None:
            job.error_code = error_code
        if error_description is not None:
            job.error_description = error_description
        if status in (IngestionJobStatus.COMPLETED, IngestionJobStatus.FAILED, IngestionJobStatus.CANCELLED):
            job.completed_at = datetime.now(timezone.utc)
        await self.session.commit()
        return job
