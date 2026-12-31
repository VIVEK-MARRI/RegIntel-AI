from datetime import datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel
from app.models.ingestion_job import IngestionJobStatus


class IngestionJobResponse(BaseModel):
    id: UUID
    document_id: UUID
    organization_id: str
    status: IngestionJobStatus
    progress_percentage: int
    attempt_count: int
    max_attempts: int
    worker_identity: Optional[str] = None
    error_code: Optional[str] = None
    error_description: Optional[str] = None
    retry_available: bool
    created_at: datetime
    started_at: Optional[datetime] = None
    heartbeat_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    model_config = {"from_attributes": True}
