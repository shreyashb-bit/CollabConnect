
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    ForeignKey,
    Enum,
    TIMESTAMP
)
from sqlalchemy.sql import func

from app.database import Base


class Verification(Base):

    __tablename__ = "verification"

    verification_id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    social_id = Column(
        Integer,
        ForeignKey("social_accounts.social_id"),
        unique=True,
        nullable=False
    )

    verification_method = Column(
        Enum("manual", "oauth"),
        nullable=True,
        server_default="manual"
    )

    proof_url = Column(
        String(255),
        nullable=True
    )

    status = Column(
        Enum("pending", "approved", "rejected"),
        nullable=True,
        server_default="pending"
    )

    reviewed_by = Column(
        Integer,
        ForeignKey("users.user_id"),
        nullable=True
    )

    submitted_at = Column(
        TIMESTAMP,
        server_default=func.current_timestamp()
    )

    reviewed_at = Column(
        TIMESTAMP,
        nullable=True
    )

    rejection_reason = Column(
        Text,
        nullable=True
    )
