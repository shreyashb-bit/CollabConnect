
from sqlalchemy.orm import Session

from app.models.payment import Payment


# 1. Create Payment

def create_payment(
    db: Session,
    collaboration_id: int,
    amount: float,
    payment_method: str
):

    new_payment = Payment(
        collaboration_id=collaboration_id,
        amount=amount,
        payment_method=payment_method,
        payment_status="pending"
    )

    db.add(new_payment)
    db.commit()
    db.refresh(new_payment)

    return new_payment


# 2. Get Payment by ID

def get_payment(
    db: Session,
    payment_id: int
):

    return db.query(Payment).filter(
        Payment.payment_id == payment_id
    ).first()


# 3. Update Payment Status

def update_payment_status(
    db: Session,
    payment_id: int,
    new_status: str
):

    allowed_statuses = [
        "pending",
        "completed",
        "failed",
        "refunded"
    ]

    if new_status not in allowed_statuses:
        raise ValueError("Invalid payment status")

    payment = get_payment(db, payment_id)

    if not payment:
        return None

    payment.payment_status = new_status

    db.commit()
    db.refresh(payment)

    return payment


# 4. Get Collaboration Payments

def get_collaboration_payments(
    db: Session,
    collaboration_id: int
):

    return db.query(Payment).filter(
        Payment.collaboration_id == collaboration_id
    ).all()
