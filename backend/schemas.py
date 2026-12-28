
from typing import Optional, Literal
from pydantic import BaseModel, Field


class CrowdReportCreate(BaseModel):
    place_id: int
    crowd_level: Literal["Low", "Moderate", "High", "Very High"]
    estimated_people: Optional[int] = Field(default=None, ge=0)

class BusinessUpdateCreate(BaseModel):
    place_id: int
    current_people: int = Field(ge=0)
    waiting_people: Optional[int] = Field(default=None, ge=0)
