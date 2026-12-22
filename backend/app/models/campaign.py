
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DECIMAL,
    ForeignKey,
    Date,
    TIMESTAMP,
    Enum
)

from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.database import Base


class Campaign(Base):

    __tablename__ = "campaigns"

    campaign_id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    brand_id = Column(
        Integer,
        ForeignKey("brands.brand_id"),
        nullable=False
    )

    title = Column(
        String(150),
        nullable=False
    )

    description = Column(
        Text,
        nullable=True
    )

    niche = Column(
        String(100),
        nullable=False
    )

    platform = Column(
        Enum(
            "Instagram",
            "YouTube",
            "Facebook",
            "LinkedIn"
        ),
        nullable=False
    )

    budget_min = Column(
        DECIMAL(10, 2),
        nullable=True
    )

    budget_max = Column(
        DECIMAL(10, 2),
        nullable=True
    )

    requirements = Column(
        Text,
        nullable=True
    )

    start_date = Column(
        Date,
        nullable=True
    )

    end_date = Column(
        Date,
        nullable=True
    )

    status = Column(
        Enum(
            "draft",
            "active",
            "paused",
            "completed",
            "cancelled"
        ),
        server_default="draft",
        nullable=True
    )

    created_at = Column(
        TIMESTAMP,
        server_default=func.current_timestamp(),
        nullable=True
    )

    brand = relationship(
        "Brand",
        backref="campaigns"
    )
