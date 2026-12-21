
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.user import UserCreate, UserLogin
from app.services.auth_service import register_user, login_user
from app.core.dependencies import get_current_user


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


# 1. User Registration

@router.post(
    "/register",
    status_code=status.HTTP_201_CREATED
)
def register(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):

    return register_user(
        db=db,
        user_data=user_data
    )


# 2. User Login

@router.post("/login")
def login(
    user_data: UserLogin,
    db: Session = Depends(get_db)
):

    return login_user(
        db=db,
        user_data=user_data
    )


# 3. Get Current User Profile

@router.get("/me")
def get_profile(
    current_user=Depends(get_current_user)
):

    return current_user
