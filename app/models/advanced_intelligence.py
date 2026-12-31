import uuid
from datetime import date, datetime, timezone
from enum import Enum
from sqlalchemy import Date, DateTime, ForeignKey, Integer, String, Text, Uuid
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column
from app.models.document import Base
from app.models.types import PortableJSON


class RegulatoryChangeStatus(str, Enum):
    DETECTED = "DETECTED"
    VERIFIED = "VERIFIED"
    HUMAN_REVIEW = "HUMAN_REVIEW"
    REJECTED = "REJECTED"


class ComplianceAssessmentStatus(str, Enum):
    DRAFT = "DRAFT"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    HUMAN_REVIEW = "HUMAN_REVIEW"


class ComplianceCoverageStatus(str, Enum):
    FULLY_COVERED = "FULLY_COVERED"
    PARTIALLY_COVERED = "PARTIALLY_COVERED"
    NOT_COVERED = "NOT_COVERED"
    CONFLICTING_POLICY = "CONFLICTING_POLICY"
    MISSING_EVIDENCE = "MISSING_EVIDENCE"
    NOT_APPLICABLE = "NOT_APPLICABLE"
    REVIEW_REQUIRED = "REVIEW_REQUIRED"


class RemediationStatus(str, Enum):
    OPEN = "OPEN"
    ASSIGNED = "ASSIGNED"
    IN_PROGRESS = "IN_PROGRESS"
    WAITING_FOR_REVIEW = "WAITING_FOR_REVIEW"
    COMPLETED = "COMPLETED"
    REJECTED = "REJECTED"
    OVERDUE = "OVERDUE"


class ReportStatus(str, Enum):
    DRAFT = "DRAFT"
    PENDING_REVIEW = "PENDING_REVIEW"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    PUBLISHED = "PUBLISHED"


class RegulatoryAlertStatus(str, Enum):
    NEW = "NEW"
    ACKNOWLEDGED = "ACKNOWLEDGED"
    UNDER_REVIEW = "UNDER_REVIEW"
    ACTION_REQUIRED = "ACTION_REQUIRED"
    RESOLVED = "RESOLVED"
    DISMISSED = "DISMISSED"


class RegulatoryChangeRecord(Base):
    __tablename__ = "regulatory_change_records"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    organization_id: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    regulator: Mapped[str] = mapped_column(String(128), nullable=False)
    jurisdiction: Mapped[str | None] = mapped_column(String(128), nullable=True)
    original_document_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, nullable=True)
    new_document_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, nullable=True)
    diff_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
    change_category: Mapped[str] = mapped_column(String(64), nullable=False)
    affected_provisions: Mapped[list] = mapped_column(PortableJSON(), default=list, nullable=False)
    impact_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    evidence_ids: Mapped[list] = mapped_column(PortableJSON(), default=list, nullable=False)
    status: Mapped[RegulatoryChangeStatus] = mapped_column(
        SQLEnum(RegulatoryChangeStatus, name="regulatory_change_status"),
        default=RegulatoryChangeStatus.DETECTED,
        nullable=False,
        index=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )


class ComplianceAssessment(Base):
    __tablename__ = "compliance_assessments"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    organization_id: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    source_document_ids: Mapped[list] = mapped_column(PortableJSON(), default=list, nullable=False)
    status: Mapped[ComplianceAssessmentStatus] = mapped_column(
        SQLEnum(ComplianceAssessmentStatus, name="compliance_assessment_status"),
        default=ComplianceAssessmentStatus.DRAFT,
        nullable=False,
        index=True,
    )
    findings: Mapped[list] = mapped_column(PortableJSON(), default=list, nullable=False)
    evidence_ids: Mapped[list] = mapped_column(PortableJSON(), default=list, nullable=False)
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


class RemediationAction(Base):
    __tablename__ = "remediation_actions"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    organization_id: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    finding_id: Mapped[str] = mapped_column(String(128), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    assigned_department: Mapped[str | None] = mapped_column(String(128), nullable=True)
    responsible_owner: Mapped[str | None] = mapped_column(String(128), nullable=True)
    priority: Mapped[str] = mapped_column(String(16), default="medium", nullable=False)
    due_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    status: Mapped[RemediationStatus] = mapped_column(
        SQLEnum(RemediationStatus, name="remediation_status"),
        default=RemediationStatus.OPEN,
        nullable=False,
        index=True,
    )
    evidence_ids: Mapped[list] = mapped_column(PortableJSON(), default=list, nullable=False)
    reviewer_comments: Mapped[list] = mapped_column(PortableJSON(), default=list, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )


class RegulatoryIntelligenceReport(Base):
    __tablename__ = "regulatory_intelligence_reports"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    organization_id: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    report_type: Mapped[str] = mapped_column(String(64), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[ReportStatus] = mapped_column(
        SQLEnum(ReportStatus, name="report_status"),
        default=ReportStatus.DRAFT,
        nullable=False,
        index=True,
    )
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    content: Mapped[dict] = mapped_column(PortableJSON(), default=dict, nullable=False)
    evidence_ids: Mapped[list] = mapped_column(PortableJSON(), default=list, nullable=False)
    approval_history: Mapped[list] = mapped_column(PortableJSON(), default=list, nullable=False)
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


class RegulatoryAlert(Base):
    __tablename__ = "regulatory_alerts"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    organization_id: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    category: Mapped[str] = mapped_column(String(64), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    impact_explanation: Mapped[str] = mapped_column(Text, nullable=False)
    priority: Mapped[str] = mapped_column(String(16), default="medium", nullable=False)
    status: Mapped[RegulatoryAlertStatus] = mapped_column(
        SQLEnum(RegulatoryAlertStatus, name="regulatory_alert_status"),
        default=RegulatoryAlertStatus.NEW,
        nullable=False,
        index=True,
    )
    evidence_ids: Mapped[list] = mapped_column(PortableJSON(), default=list, nullable=False)
    assigned_to: Mapped[str | None] = mapped_column(String(128), nullable=True)
    audit_history: Mapped[list] = mapped_column(PortableJSON(), default=list, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
