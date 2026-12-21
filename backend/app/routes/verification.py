
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.verification import Verification

from app.core.dependencies import get_current_user


router = APIRouter(
    prefix="/verification",
    tags=["Verification"]
)


# 1. Submit Verification

@router.post("/", status_code=status.HTTP_201_CREATED)
def submit_verification(
    social_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    existing = db.query(Verification).filter(
        Verification.social_id == social_id
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Verification request already exists"
        )

    verification = Verification(
        social_id=social_id,
        status="pending"
    )

    try:
        db.add(verification)
        db.commit()
        db.refresh(verification)

    except Exception:
        db.rollback()
        raise

    return {
        "message": "Verification submitted successfully",
        "verification_id": verification.verification_id
    }


# 2. Get All Verification Requests

@router.get("/")
def get_all_verifications(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    return db.query(Verification).all()


# 3. Get Verification By ID

@router.get("/{verification_id}")
def get_verification_by_id(
    verification_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    verification = db.query(Verification).filter(
        Verification.verification_id == verification_id
    ).first()

    if not verification:
        raise HTTPException(
            status_code=404,
            detail="Verification not found"
        )

    return verification


# 4. Approve Verification

@router.patch("/{verification_id}/approve")
def approve_verification(
    verification_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    verification = db.query(Verification).filter(
        Verification.verification_id == verification_id
    ).first()

    if not verification:
        raise HTTPException(
            status_code=404,
            detail="Verification not found"
        )

    verification.status = "approved"

    try:
        db.commit()
        db.refresh(verification)

    except Exception:
        db.rollback()
        raise

    return {
        "message": "Verification approved successfully"
    }


# 5. Reject Verification

@router.patch("/{verification_id}/reject")
def reject_verification(
    verification_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    verification = db.query(Verification).filter(
        Verification.verification_id == verification_id
    ).first()

    if not verification:
        raise HTTPException(
            status_code=404,
            detail="Verification not found"
        )

    verification.status = "rejected"

    try:
        db.commit()
        db.refresh(verification)

    except Exception:
        db.rollback()
        raise

    return {
        "message": "Verification rejected successfully"
    }
