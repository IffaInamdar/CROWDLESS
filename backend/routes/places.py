from fastapi import APIRouter, Depends, HTTPException
from fastapi import APIRouter, Depends
from sqlmodel import Session, select

from backend.database import get_session
from backend.models import Place

router = APIRouter(
    prefix="/places",
    tags=["Places"]
)


# Add a new place
@router.post("/")
def add_place(
    place: Place,
    session: Session = Depends(get_session)
):
    session.add(place)
    session.commit()
    session.refresh(place)

    return {
        "message": "Place added successfully!",
        "place": place
    }

    
# Display all places
@router.get("/")
def get_places(
    session: Session = Depends(get_session)
):
    statement = select(Place)
    places = session.exec(statement).all()

    return places

@router.put("/{place_id}")
def update_place(
    place_id: int,
    updated_data: dict,
    session: Session = Depends(get_session)
):
    place = session.get(Place, place_id)

    if not place:
        raise HTTPException(status_code=404, detail="Place not found")

    if "latitude" in updated_data:
        place.latitude = updated_data["latitude"]

    if "longitude" in updated_data:
        place.longitude = updated_data["longitude"]

    session.add(place)
    session.commit()
    session.refresh(place)

    return {
        "message": "Place updated successfully",
        "place": place
    }