
from sqlalchemy import (
    Column,
    Integer,
    Text,
    DECIMAL,
    ForeignKey,
    TIMESTAMP,
    UniqueConstraint
)
from sqlalchemy.sql import func

from app.database import Base


class Review(Base):

    __tablename__ = "reviews"

    # Unique Constraint
    __table_args__ = (
        UniqueConstraint(
            "collaboration_id",
            "reviewer_user_id",
            name="uq_collaboration_reviewer"
        ),
    )

    # Primary Key
    review_id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    # Foreign Keys
    collaboration_id = Column(
        Integer,
        ForeignKey("collaborations.collaboration_id"),
        nullable=False
    )

    reviewer_user_id = Column(
        Integer,
        ForeignKey("users.user_id"),
        nullable=False
    )

    reviewed_user_id = Column(
        Integer,
        ForeignKey("users.user_id"),
        nullable=False
    )

    # Review Details
    rating = Column(
        DECIMAL(2, 1),
        nullable=False
    )

    comment = Column(
        Text,
        nullable=True
    )

    # Timestamp
    created_at = Column(
        TIMESTAMP,
        nullable=True,
        server_default=func.current_timestamp()
    )
