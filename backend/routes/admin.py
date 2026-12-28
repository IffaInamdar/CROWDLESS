
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from backend.database import get_session
from backend.models import CrowdReport
from backend.security import require_role

router = APIRouter(
    prefix="/admin",
    tags=["Admin Moderation"]
)


# View all pending crowd reports
@router.get("/reports/pending")
def get_pending_reports(
    session: Session = Depends(get_session),
    current_user=Depends(require_role("admin"))
):
    statement = select(CrowdReport).where(
        CrowdReport.status == "pending"
    )

    reports = session.exec(statement).all()

    return {
        "total_pending": len(reports),
        "reports": reports
    }


# Approve or reject a crowd report
@router.patch("/reports/{report_id}")
def moderate_report(
    report_id: int,
    status: Literal["approved", "rejected"],
    session: Session = Depends(get_session),
    current_user=Depends(require_role("admin"))
):
    report = session.get(CrowdReport, report_id)

    if not report:
        raise HTTPException(
            status_code=404,
            detail="Report not found"
        )

    if report.status != "pending":
        raise HTTPException(
            status_code=400,
            detail="This report has already been reviewed"
        )

    report.status = status

    session.add(report)
    session.commit()
    session.refresh(report)

    return {
        "message": f"Report {status} successfully!",
        "report_id": report.id,
        "status": report.status
    }
