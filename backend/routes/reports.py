
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from backend.database import get_session
from backend.models import CrowdReport, Place
from backend.schemas import CrowdReportCreate
from backend.security import require_role

router = APIRouter(
    prefix="/reports",
    tags=["Crowd Reports"]
)


# API 1: Submit a crowd report
@router.post("/")
def submit_report(
    report: CrowdReportCreate,
    session: Session = Depends(get_session),
    current_user = Depends(require_role("visitor"))
):
    # Check whether the place exists
    place = session.get(Place, report.place_id)

    if not place:
        raise HTTPException(
            status_code=404,
            detail="Place not found"
        )

    # Create a new crowd report
    new_report = CrowdReport(
        place_id=report.place_id,
        crowd_level=report.crowd_level,
        estimated_people=report.estimated_people
    )

    session.add(new_report)
    session.commit()
    session.refresh(new_report)

    return {
        "message": "Crowd report submitted successfully!",
        "report": new_report
    }


# API 2: Get reports for a particular place
@router.get("/{place_id}")
def get_reports(
    place_id: int,
    session: Session = Depends(get_session)
):
    place = session.get(Place, place_id)

    if not place:
        raise HTTPException(
            status_code=404,
            detail="Place not found"
        )

    statement = select(CrowdReport).where(
        CrowdReport.place_id == place_id
    )

    reports = session.exec(statement).all()

    return reports
