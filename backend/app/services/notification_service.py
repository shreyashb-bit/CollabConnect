
from sqlalchemy.orm import Session

from app.models.notification import Notification


# 1. Create Notification

def create_notification(
    db: Session,
    user_id: int,
    title: str,
    message: str,
    notification_type: str = "system"
):

    # Validate notification type
    allowed_types = [
        "campaign",
        "collaboration",
        "payment",
        "verification",
        "system"
    ]

    if notification_type not in allowed_types:
        raise ValueError("Invalid notification type")

    # Create notification
    new_notification = Notification(
        user_id=user_id,
        title=title,
        message=message,
        notification_type=notification_type
    )

    db.add(new_notification)
    db.commit()
    db.refresh(new_notification)

    return new_notification


# 2. Get User Notifications

def get_user_notifications(
    db: Session,
    user_id: int
):

    notifications = db.query(Notification).filter(
        Notification.user_id == user_id
    ).order_by(
        Notification.created_at.desc()
    ).all()

    return notifications


# 3. Mark Notification as Read

def mark_notification_read(
    db: Session,
    notification_id: int,
    user_id: int
):

    notification = db.query(Notification).filter(
        Notification.notification_id == notification_id,
        Notification.user_id == user_id
    ).first()

    if not notification:
        return None

    notification.is_read = True

    db.commit()
    db.refresh(notification)

    return notification


# 4. Delete Notification

def delete_notification(
    db: Session,
    notification_id: int,
    user_id: int
):

    notification = db.query(Notification).filter(
        Notification.notification_id == notification_id,
        Notification.user_id == user_id
    ).first()

    if not notification:
        return False

    db.delete(notification)
    db.commit()

    return True
