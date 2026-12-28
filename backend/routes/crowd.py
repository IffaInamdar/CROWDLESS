

from datetime import datetime, timezone, timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from backend.database import get_session
from backend.models import Place, BusinessUpdate, CrowdReport

router = APIRouter(prefix="/crowd", tags=["Crowd Status"])


def calculate_crowd_level(percentage):
    if percentage <= 30:
        return "Low"
    elif percentage <= 60:
        return "Moderate"
    elif percentage <= 85:
        return "High"
    else:
        return "Very High"


@router.get("/{place_id}")
def get_crowd_status(
    place_id: int,
    session: Session = Depends(get_session)
):
    place = session.get(Place, place_id)

    if not place:
        raise HTTPException(
            status_code=404,
            detail="Place not found"
        )

    now = datetime.now(timezone.utc)
    freshness_limit = now - timedelta(minutes=30)

    # 1. Check recent business updates first
    statement = (
        select(BusinessUpdate)
        .where(BusinessUpdate.place_id == place_id)
        .order_by(BusinessUpdate.updated_at.desc())
    )

    updates = session.exec(statement).all()

    for latest in updates:
        updated_at = latest.updated_at

        if updated_at.tzinfo is None:
            updated_at = updated_at.replace(tzinfo=timezone.utc)

        if updated_at >= freshness_limit:

            if place.capacity and place.capacity > 0:
                percentage = (
                    latest.current_people / place.capacity
                ) * 100

                level = calculate_crowd_level(percentage)
            else:
                percentage = None
                level = "Unavailable"

            return {
                "place": place.name,
                "crowd_level": level,
                "current_people": latest.current_people,
                "capacity": place.capacity,
                "occupancy_percentage": (
                    round(percentage, 2)
                    if percentage is not None else None
                ),
                "waiting_people": latest.waiting_people,
                "source": "Business update",
                "updated_at": latest.updated_at,
                "data_status": "Fresh"
            }

    # 2. If no fresh business update, check approved visitor reports
    report_statement = (
        select(CrowdReport)
        .where(
            CrowdReport.place_id == place_id,
            CrowdReport.status == "approved"
        )
        .order_by(CrowdReport.submitted_at.desc())
    )

    reports = session.exec(report_statement).all()

    for report in reports:
        submitted_at = report.submitted_at

        if submitted_at.tzinfo is None:
            submitted_at = submitted_at.replace(tzinfo=timezone.utc)

        if submitted_at >= freshness_limit:
            return {
                "place": place.name,
                "crowd_level": report.crowd_level,
                "estimated_people": report.estimated_people,
                "source": "Approved visitor report",
                "updated_at": report.submitted_at,
                "data_status": "Fresh"
            }

    # 3. No fresh information available
    return {
        "place": place.name,
        "crowd_level": "Unavailable",
        "message": "Live crowd information is currently unavailable.",
        "source": None,
        "data_status": "No fresh approved information available"
    }
