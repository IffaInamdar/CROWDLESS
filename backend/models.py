
from typing import Optional
from datetime import datetime, timezone

from sqlmodel import SQLModel, Field


# 1. USER TABLE
class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    email: str = Field(index=True, unique=True)
    password_hash: str
    role: str = "visitor"
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )


# 2. PLACE TABLE
class Place(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True)
    category: str
    address: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    capacity: Optional[int] = None
    is_verified: bool = False


# 3. CROWD REPORT TABLE
class CrowdReport(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    place_id: int = Field(foreign_key="place.id")
    crowd_level: str
    estimated_people: Optional[int] = None
    submitted_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    status: str = "pending"


# 4. BUSINESS UPDATE TABLE
class BusinessUpdate(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    place_id: int = Field(foreign_key="place.id")
    current_people: int
    waiting_people: Optional[int] = None
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
