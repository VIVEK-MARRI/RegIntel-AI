import uuid
from datetime import datetime, timezone
from enum import Enum
from sqlalchemy import DateTime, Integer, String, Text, Uuid
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column
from app.models.document import Base
from app.models.types import PortableJSON


class AgentWorkflowStatus(str, Enum):
    PLANNED = "PLANNED"
    QUEUED = "QUEUED"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    WAITING_FOR_REVIEW = "WAITING_FOR_REVIEW"
    CANCELLED = "CANCELLED"


class AgentWorkflow(Base):
    __tablename__ = "agent_workflows"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    organization_id: Mapped[str] = mapped_column(String(128), index=True, nullable=False)
    user_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
    workflow_type: Mapped[str] = mapped_column(String(64), nullable=False)
    status: Mapped[AgentWorkflowStatus] = mapped_column(
        SQLEnum(AgentWorkflowStatus, name="agent_workflow_status"),
        default=AgentWorkflowStatus.PLANNED,
        nullable=False,
        index=True,
    )
    current_stage: Mapped[str | None] = mapped_column(String(64), nullable=True)
    plan: Mapped[dict] = mapped_column(PortableJSON(), default=dict, nullable=False)
    artifacts: Mapped[list] = mapped_column(PortableJSON(), default=list, nullable=False)
    checkpoints: Mapped[list] = mapped_column(PortableJSON(), default=list, nullable=False)
    retry_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    error_code: Mapped[str | None] = mapped_column(String(64), nullable=True)
    error_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
