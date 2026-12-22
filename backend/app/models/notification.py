
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    ForeignKey,
    Enum,
    Boolean,
    TIMESTAMP
)
from sqlalchemy.sql import func

from app.database import Base


class Notification(Base):

    __tablename__ = "notifications"

    notification_id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    user_id = Column(
        Integer,
        ForeignKey("users.user_id"),
        nullable=False
    )

    title = Column(
        String(150),
        nullable=False
    )

    message = Column(
        Text,
        nullable=False
    )

    notification_type = Column(
        Enum(
            "campaign",
            "collaboration",
            "payment",
            "verification",
            "system"
        ),
        nullable=False,
        server_default="system"
    )

    is_read = Column(
        Boolean,
        nullable=True,
        server_default="0"
    )

    created_at = Column(
        TIMESTAMP,
        server_default=func.current_timestamp()
    )
