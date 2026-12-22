
from sqlalchemy.orm import Session

from app.models.verification import Verification


# 1. Submit Verification Request

def submit_verification(
    db: Session,
    user_id: int,
    document_type: str,
    document_url: str
):

    verification = Verification(
        user_id=user_id,
        document_type=document_type,
        document_url=document_url,
        status="pending"
    )

    db.add(verification)
    db.commit()
    db.refresh(verification)

    return verification


# 2. Get User Verification

def get_user_verification(
    db: Session,
    user_id: int
):

    return db.query(Verification).filter(
        Verification.user_id == user_id
    ).all()


# 3. Update Verification Status

def update_verification_status(
    db: Session,
    verification_id: int,
    new_status: str
):

    allowed_statuses = [
        "pending",
        "approved",
        "rejected"
    ]

    if new_status not in allowed_statuses:
        raise ValueError("Invalid verification status")

    verification = db.query(Verification).filter(
        Verification.verification_id == verification_id
    ).first()

    if not verification:
        return None

    verification.status = new_status

    db.commit()
    db.refresh(verification)

    return verification


# 4. Delete Verification Request

def delete_verification(
    db: Session,
    verification_id: int
):

    verification = db.query(Verification).filter(
        Verification.verification_id == verification_id
    ).first()

    if not verification:
        return False

    db.delete(verification)
    db.commit()

    return True
