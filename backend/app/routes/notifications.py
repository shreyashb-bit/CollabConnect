
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.notification import Notification

from app.core.dependencies import get_current_user


router = APIRouter(
    prefix="/notifications",
    tags=["Notifications"]
)


# 1. Create Notification

@router.post("/", status_code=status.HTTP_201_CREATED)
def create_notification(
    user_id: int,
    message: str,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    notification = Notification(
        user_id=user_id,
        message=message,
        is_read=False
    )

    try:
        db.add(notification)
        db.commit()
        db.refresh(notification)

    except Exception:
        db.rollback()
        raise

    return notification


# 2. Get My Notifications

@router.get("/")
def get_my_notifications(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    notifications = db.query(Notification).filter(
        Notification.user_id == current_user.user_id
    ).all()

    return notifications


# 3. Get Notification By ID

@router.get("/{notification_id}")
def get_notification_by_id(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    notification = db.query(Notification).filter(
        Notification.notification_id == notification_id,
        Notification.user_id == current_user.user_id
    ).first()

    if not notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found"
        )

    return notification


# 4. Mark Notification As Read

@router.patch("/{notification_id}/read")
def mark_notification_read(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    notification = db.query(Notification).filter(
        Notification.notification_id == notification_id,
        Notification.user_id == current_user.user_id
    ).first()

    if not notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found"
        )

    notification.is_read = True

    try:
        db.commit()
        db.refresh(notification)

    except Exception:
        db.rollback()
        raise

    return {
        "message": "Notification marked as read"
    }


# 5. Delete Notification

@router.delete("/{notification_id}")
def delete_notification(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user)
):

    notification = db.query(Notification).filter(
        Notification.notification_id == notification_id,
        Notification.user_id == current_user.user_id
    ).first()

    if not notification:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Notification not found"
        )

    try:
        db.delete(notification)
        db.commit()

    except Exception:
        db.rollback()
        raise

    return {
        "message": "Notification deleted successfully"
    }
