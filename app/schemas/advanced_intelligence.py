from datetime import date, datetime
from typing import Any, Dict, List, Optional
from uuid import UUID
from pydantic import BaseModel, Field
from app.models.advanced_intelligence import (
    ComplianceAssessmentStatus,
    RemediationStatus,
    ReportStatus,
    RegulatoryAlertStatus,
)


class ComplianceAssessmentCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    source_document_ids: List[str] = Field(default_factory=list)
    findings: List[Dict[str, Any]] = Field(default_factory=list)
    evidence_ids: List[str] = Field(default_factory=list)


class ComplianceAssessmentResponse(BaseModel):
    id: UUID
    organization_id: str
    title: str
    status: ComplianceAssessmentStatus
    source_document_ids: List[str]
    findings: List[Dict[str, Any]]
    evidence_ids: List[str]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class RemediationCreate(BaseModel):
    finding_id: str = Field(..., min_length=1, max_length=128)
    description: str = Field(..., min_length=1)
    assigned_department: Optional[str] = None
    responsible_owner: Optional[str] = None
    priority: str = "medium"
    due_date: Optional[date] = None
    evidence_ids: List[str] = Field(default_factory=list)


class RemediationResponse(BaseModel):
    id: UUID
    organization_id: str
    finding_id: str
    description: str
    assigned_department: Optional[str]
    responsible_owner: Optional[str]
    priority: str
    due_date: Optional[date]
    status: RemediationStatus
    evidence_ids: List[str]
    reviewer_comments: List[Dict[str, Any]]
    created_at: datetime

    model_config = {"from_attributes": True}


class ReportCreate(BaseModel):
    report_type: str = Field(..., min_length=1, max_length=64)
    title: str = Field(..., min_length=1, max_length=255)
    content: Dict[str, Any] = Field(default_factory=dict)
    evidence_ids: List[str] = Field(default_factory=list)


class ReportResponse(BaseModel):
    id: UUID
    organization_id: str
    report_type: str
    title: str
    status: ReportStatus
    version: int
    content: Dict[str, Any]
    evidence_ids: List[str]
    approval_history: List[Dict[str, Any]]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class RegulatoryAlertCreate(BaseModel):
    category: str = Field(..., min_length=1, max_length=64)
    title: str = Field(..., min_length=1, max_length=255)
    impact_explanation: str = Field(..., min_length=1)
    priority: str = "medium"
    evidence_ids: List[str] = Field(default_factory=list)
    assigned_to: Optional[str] = None


class RegulatoryAlertResponse(BaseModel):
    id: UUID
    organization_id: str
    category: str
    title: str
    impact_explanation: str
    priority: str
    status: RegulatoryAlertStatus
    evidence_ids: List[str]
    assigned_to: Optional[str]
    audit_history: List[Dict[str, Any]]
    created_at: datetime

    model_config = {"from_attributes": True}
