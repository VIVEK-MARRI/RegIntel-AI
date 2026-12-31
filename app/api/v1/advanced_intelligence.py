from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db_session
from app.models.advanced_intelligence import (
    ComplianceAssessment,
    ComplianceAssessmentStatus,
    RemediationAction,
    RemediationStatus,
    RegulatoryIntelligenceReport,
    ReportStatus,
    RegulatoryAlert,
    RegulatoryAlertStatus,
)
from app.schemas.advanced_intelligence import (
    ComplianceAssessmentCreate,
    ComplianceAssessmentResponse,
    RemediationCreate,
    RemediationResponse,
    ReportCreate,
    ReportResponse,
    RegulatoryAlertCreate,
    RegulatoryAlertResponse,
)
from app.security.api import require_access_principal
from app.security.rbac import Principal


router = APIRouter(prefix="/advanced", tags=["advanced-intelligence"])


@router.post("/compliance-assessments", response_model=ComplianceAssessmentResponse)
async def create_compliance_assessment(
    request: ComplianceAssessmentCreate,
    db: AsyncSession = Depends(get_db_session),
    principal: Principal = Depends(require_access_principal),
) -> ComplianceAssessment:
    item = ComplianceAssessment(
        organization_id=principal.organization_id,
        title=request.title,
        source_document_ids=request.source_document_ids,
        status=ComplianceAssessmentStatus.DRAFT,
        findings=request.findings,
        evidence_ids=request.evidence_ids,
    )
    db.add(item)
    await db.commit()
    await db.refresh(item)
    return item


@router.get("/compliance-assessments")
async def list_compliance_assessments(
    db: AsyncSession = Depends(get_db_session),
    principal: Principal = Depends(require_access_principal),
):
    rows = (
        await db.execute(
            select(ComplianceAssessment)
            .where(ComplianceAssessment.organization_id == principal.organization_id)
            .order_by(ComplianceAssessment.created_at.desc())
        )
    ).scalars().all()
    return [ComplianceAssessmentResponse.model_validate(row).model_dump(mode="json") for row in rows]


@router.post("/remediation", response_model=RemediationResponse)
async def create_remediation(
    request: RemediationCreate,
    db: AsyncSession = Depends(get_db_session),
    principal: Principal = Depends(require_access_principal),
) -> RemediationAction:
    item = RemediationAction(
        organization_id=principal.organization_id,
        finding_id=request.finding_id,
        description=request.description,
        assigned_department=request.assigned_department,
        responsible_owner=request.responsible_owner,
        priority=request.priority,
        due_date=request.due_date,
        status=RemediationStatus.OPEN,
        evidence_ids=request.evidence_ids,
        reviewer_comments=[],
    )
    db.add(item)
    await db.commit()
    await db.refresh(item)
    return item


@router.post("/reports", response_model=ReportResponse)
async def create_report(
    request: ReportCreate,
    db: AsyncSession = Depends(get_db_session),
    principal: Principal = Depends(require_access_principal),
) -> RegulatoryIntelligenceReport:
    item = RegulatoryIntelligenceReport(
        organization_id=principal.organization_id,
        report_type=request.report_type,
        title=request.title,
        status=ReportStatus.DRAFT,
        version=1,
        content=request.content,
        evidence_ids=request.evidence_ids,
        approval_history=[],
    )
    db.add(item)
    await db.commit()
    await db.refresh(item)
    return item


@router.post("/alerts", response_model=RegulatoryAlertResponse)
async def create_advanced_alert(
    request: RegulatoryAlertCreate,
    db: AsyncSession = Depends(get_db_session),
    principal: Principal = Depends(require_access_principal),
) -> RegulatoryAlert:
    item = RegulatoryAlert(
        organization_id=principal.organization_id,
        category=request.category,
        title=request.title,
        impact_explanation=request.impact_explanation,
        priority=request.priority,
        evidence_ids=request.evidence_ids,
        assigned_to=request.assigned_to,
        audit_history=[],
    )
    db.add(item)
    await db.commit()
    await db.refresh(item)
    return item


@router.patch("/alerts/{alert_id}/status")
async def update_alert_status(
    alert_id: UUID,
    status: RegulatoryAlertStatus,
    db: AsyncSession = Depends(get_db_session),
    principal: Principal = Depends(require_access_principal),
) -> RegulatoryAlertResponse:
    item = (
        await db.execute(
            select(RegulatoryAlert).where(
                RegulatoryAlert.id == alert_id,
                RegulatoryAlert.organization_id == principal.organization_id,
            )
        )
    ).scalars().first()
    if item is None:
        raise HTTPException(status_code=404, detail="Alert not found")
    item.status = status
    item.audit_history = [
        *item.audit_history,
        {"status": status.value, "timestamp": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat()},
    ]
    await db.commit()
    await db.refresh(item)
    return item


@router.get("/alerts")
async def list_advanced_alerts(
    db: AsyncSession = Depends(get_db_session),
    principal: Principal = Depends(require_access_principal),
):
    rows = (
        await db.execute(
            select(RegulatoryAlert)
            .where(RegulatoryAlert.organization_id == principal.organization_id)
            .order_by(RegulatoryAlert.created_at.desc())
        )
    ).scalars().all()
    return [RegulatoryAlertResponse.model_validate(row).model_dump(mode="json") for row in rows]


@router.get("/remediation")
async def list_remediation(
    db: AsyncSession = Depends(get_db_session),
    principal: Principal = Depends(require_access_principal),
):
    rows = (
        await db.execute(
            select(RemediationAction)
            .where(RemediationAction.organization_id == principal.organization_id)
            .order_by(RemediationAction.created_at.desc())
        )
    ).scalars().all()
    return [RemediationResponse.model_validate(row).model_dump(mode="json") for row in rows]


@router.get("/reports")
async def list_reports(
    db: AsyncSession = Depends(get_db_session),
    principal: Principal = Depends(require_access_principal),
):
    rows = (
        await db.execute(
            select(RegulatoryIntelligenceReport)
            .where(RegulatoryIntelligenceReport.organization_id == principal.organization_id)
            .order_by(RegulatoryIntelligenceReport.created_at.desc())
        )
    ).scalars().all()
    return [ReportResponse.model_validate(row).model_dump(mode="json") for row in rows]


@router.patch("/reports/{report_id}/status")
async def update_report_status(
    report_id: UUID,
    status: ReportStatus,
    reviewer: str = "system",
    db: AsyncSession = Depends(get_db_session),
    principal: Principal = Depends(require_access_principal),
) -> ReportResponse:
    report = (
        await db.execute(
            select(RegulatoryIntelligenceReport).where(
                RegulatoryIntelligenceReport.id == report_id,
                RegulatoryIntelligenceReport.organization_id == principal.organization_id,
            )
        )
    ).scalars().first()
    if report is None:
        raise HTTPException(status_code=404, detail="Report not found")
    report.status = status
    report.approval_history = [
        *report.approval_history,
        {"status": status.value, "reviewer": reviewer, "timestamp": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat()},
    ]
    await db.commit()
    await db.refresh(report)
    return report


@router.patch("/remediation/{remediation_id}/status")
async def update_remediation_status(
    remediation_id: UUID,
    status: RemediationStatus,
    db: AsyncSession = Depends(get_db_session),
    principal: Principal = Depends(require_access_principal),
) -> RemediationResponse:
    item = (
        await db.execute(
            select(RemediationAction).where(
                RemediationAction.id == remediation_id,
                RemediationAction.organization_id == principal.organization_id,
            )
        )
    ).scalars().first()
    if item is None:
        raise HTTPException(status_code=404, detail="Remediation action not found")
    item.status = status
    await db.commit()
    await db.refresh(item)
    return item


@router.get("/reports/{report_id}/export/{format}")
async def export_report(
    report_id: UUID,
    format: str,
    db: AsyncSession = Depends(get_db_session),
    principal: Principal = Depends(require_access_principal),
) -> Response:
    report = (
        await db.execute(
            select(RegulatoryIntelligenceReport).where(
                RegulatoryIntelligenceReport.id == report_id,
                RegulatoryIntelligenceReport.organization_id == principal.organization_id,
            )
        )
    ).scalars().first()
    if report is None:
        raise HTTPException(status_code=404, detail="Report not found")

    text = "\n".join(
        f"{key}: {value}"
        for key, value in report.content.items()
    )
    filename = f"{report.title}.{format.lower()}"
    if format.lower() == "pdf":
        import fitz

        pdf = fitz.open()
        page = pdf.new_page()
        page.insert_text((72, 72), text[:12000])
        data = pdf.tobytes()
        pdf.close()
        return Response(
            content=data,
            media_type="application/pdf",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )
    if format.lower() == "docx":
        from zipfile import ZipFile, ZIP_DEFLATED
        import io
        import html

        document_xml = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
            '<w:body>'
            + "".join(
                f"<w:p><w:r><w:t>{html.escape(line)}</w:t></w:r></w:p>"
                for line in text.splitlines()
            )
            + '<w:sectPr/></w:body></w:document>'
        )
        buffer = io.BytesIO()
        with ZipFile(buffer, "w", ZIP_DEFLATED) as archive:
            archive.writestr("[Content_Types].xml", '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>')
            archive.writestr("_rels/.rels", '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>')
            archive.writestr("word/document.xml", document_xml)
        return Response(
            content=buffer.getvalue(),
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            headers={"Content-Disposition": f'attachment; filename="{filename}"'},
        )
    raise HTTPException(status_code=400, detail="Unsupported report format")
