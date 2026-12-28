
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from backend.database import get_session
from backend.models import Place, BusinessUpdate
from backend.schemas import BusinessUpdateCreate
from backend.security import require_role

router = APIRouter(
    prefix="/business",
    tags=["Business Updates"]
)


# API 1: Submit occupancy update
@router.post("/occupancy")
def update_occupancy(
    data: BusinessUpdateCreate,
    session: Session = Depends(get_session),
    current_user = Depends(require_role("business"))
):
    place = session.get(Place, data.place_id)

    if not place:
        raise HTTPException(
            status_code=404,
            detail="Place not found"
        )

    if place.capacity is None:
        raise HTTPException(
            status_code=400,
            detail="Place capacity is not configured"
        )

    if data.current_people > place.capacity:
        raise HTTPException(
            status_code=400,
            detail="Current people cannot exceed capacity"
        )

    update = BusinessUpdate(
        place_id=data.place_id,
        current_people=data.current_people,
        waiting_people=data.waiting_people
    )

    session.add(update)
    session.commit()
    session.refresh(update)

    occupancy = (
        data.current_people / place.capacity
    ) * 100

    return {
        "message": "Business occupancy updated successfully!",
        "place_name": place.name,
        "current_people": data.current_people,
        "capacity": place.capacity,
        "occupancy_percentage": round(occupancy, 2),
        "waiting_people": data.waiting_people
    }


# API 2: Get occupancy updates
@router.get("/occupancy/{place_id}")
def get_occupancy(
    place_id: int,
    session: Session = Depends(get_session)
):
    place = session.get(Place, place_id)

    if not place:
        raise HTTPException(
            status_code=404,
            detail="Place not found"
        )

    statement = (
        select(BusinessUpdate)
        .where(BusinessUpdate.place_id == place_id)
        .order_by(BusinessUpdate.updated_at.desc())
    )

    updates = session.exec(statement).all()

    if not updates:
        return {
            "message": "No business updates available"
        }

    latest = updates[0]

    occupancy = None
    if place.capacity:
        occupancy = round(
            latest.current_people / place.capacity * 100, 2
        )

    return {
        "place_name": place.name,
        "current_people": latest.current_people,
        "capacity": place.capacity,
        "occupancy_percentage": occupancy,
        "waiting_people": latest.waiting_people,
        "updated_at": latest.updated_at
    }
