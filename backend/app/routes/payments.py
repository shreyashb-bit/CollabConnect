
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.payment import Payment

from app.core.dependencies import get_current_user


router = APIRouter(
    prefix="/payments",
    tags=["Payments"]
)


# 1. Get All Payments

@router.get("/")
def get_all_payments(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    payments = db.query(Payment).all()

    return payments


# 2. Get Payment By ID

@router.get("/{payment_id}")
def get_payment_by_id(
    payment_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    payment = db.query(Payment).filter(
        Payment.payment_id == payment_id
    ).first()

    if not payment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment not found"
        )

    return payment


# 3. Update Payment Status

@router.patch("/{payment_id}/status")
def update_payment_status(
    payment_id: int,
    new_status: str,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    payment = db.query(Payment).filter(
        Payment.payment_id == payment_id
    ).first()

    if not payment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment not found"
        )

    allowed_status = [
        "pending",
        "completed",
        "failed",
        "refunded"
    ]

    if new_status not in allowed_status:
        raise HTTPException(
            status_code=400,
            detail="Invalid payment status"
        )

    payment.status = new_status

    try:
        db.commit()
        db.refresh(payment)

    except Exception:
        db.rollback()
        raise

    return payment


# 4. Delete Payment

@router.delete("/{payment_id}")
def delete_payment(
    payment_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    payment = db.query(Payment).filter(
        Payment.payment_id == payment_id
    ).first()

    if not payment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment not found"
        )

    try:
        db.delete(payment)
        db.commit()

    except Exception:
        db.rollback()
        raise

    return {
        "message": "Payment deleted successfully"
    }
