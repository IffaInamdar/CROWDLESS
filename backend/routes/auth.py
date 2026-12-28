from backend.security import create_access_token
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from pydantic import BaseModel, EmailStr
from pwdlib import PasswordHash

from backend.database import get_session
from backend.models import User
from backend.security import get_current_user

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

password_hash = PasswordHash.recommended()


class UserRegister(BaseModel):
    name: str
    email: EmailStr
    password: str
    role: str = "visitor"


class UserLogin(BaseModel):
    email: EmailStr
    password: str


@router.post("/register")
def register_user(
    data: UserRegister,
    session: Session = Depends(get_session)
):
    if data.role not in ["visitor", "business"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid user role"
        )

    existing_user = session.exec(
        select(User).where(User.email == data.email)
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    if len(data.password) < 8:
        raise HTTPException(
            status_code=400,
            detail="Password must have at least 8 characters"
        )

    user = User(
        name=data.name,
        email=data.email,
        password_hash=password_hash.hash(data.password),
        role=data.role
    )

    session.add(user)
    session.commit()
    session.refresh(user)

    return {
        "message": "Registration successful!",
        "user_id": user.id,
        "name": user.name,
        "role": user.role
    }




@router.post("/login")
def login_user(
    data: UserLogin,
    session: Session = Depends(get_session)
):
    user = session.exec(
        select(User).where(User.email == data.email)
    ).first()

    if not user or not password_hash.verify(
        data.password, user.password_hash
    ):
        raise HTTPException(
            status_code=401,
            detail="Incorrect email or password"
        )

    access_token = create_access_token(user.id)

    return {
        "message": "Login successful!",
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": user.id,
        "name": user.name,
        "role": user.role
    }


@router.get("/me")
def get_my_profile(
    current_user: User = Depends(get_current_user)
):
    return {
        "user_id": current_user.id,
        "name": current_user.name,
        "email": current_user.email,
        "role": current_user.role
    }



