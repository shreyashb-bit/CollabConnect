
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db

from app.models.user import User
from app.models.brand import Brand
from app.models.influencer import Influencer
from app.models.application import Application
from app.models.collaboration import Collaboration
from app.models.payment import Payment

from app.core.dependencies import get_current_user


router = APIRouter(
    prefix="/admin",
    tags=["Admin"]
)


# Admin Authorization

def check_admin(current_user):

    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )


# 1. Get Dashboard Statistics

@router.get("/dashboard")
def admin_dashboard(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    check_admin(current_user)

    return {
        "total_users": db.query(User).count(),
        "total_brands": db.query(Brand).count(),
        "total_influencers": db.query(Influencer).count(),
        "total_applications": db.query(Application).count(),
        "total_collaborations": db.query(Collaboration).count(),
        "total_payments": db.query(Payment).count()
    }


# 2. Get All Users

@router.get("/users")
def get_all_users(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    check_admin(current_user)

    return db.query(User).all()


# 3. Get User By ID

@router.get("/users/{user_id}")
def get_user_by_id(
    user_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    check_admin(current_user)

    user = db.query(User).filter(
        User.user_id == user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return user


# 4. Delete User

@router.delete("/users/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    check_admin(current_user)

    if current_user.user_id == user_id:
        raise HTTPException(
            status_code=400,
            detail="Admin cannot delete their own account here"
        )

    user = db.query(User).filter(
        User.user_id == user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    try:
        db.delete(user)
        db.commit()

    except Exception:
        db.rollback()
        raise

    return {
        "message": "User deleted successfully"
    }


# 5. Get All Applications

@router.get("/applications")
def admin_get_applications(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    check_admin(current_user)

    return db.query(Application).all()


# 6. Get All Payments

@router.get("/payments")
def admin_get_payments(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    check_admin(current_user)

    return db.query(Payment).all()
