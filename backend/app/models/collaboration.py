
from sqlalchemy import (
    Column,
    Integer,
    Text,
    DECIMAL,
    ForeignKey,
    TIMESTAMP,
    Enum,
    UniqueConstraint
)

from sqlalchemy.sql import func
from sqlalchemy.schema import FetchedValue
from sqlalchemy.orm import relationship

from app.database import Base


class Collaboration(Base):

    __tablename__ = "collaborations"

    __table_args__ = (
        UniqueConstraint(
            "campaign_id",
            "influencer_id",
            name="uq_campaign_influencer"
        ),
    )

    collaboration_id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    campaign_id = Column(
        Integer,
        ForeignKey("campaigns.campaign_id"),
        nullable=False
    )

    influencer_id = Column(
        Integer,
        ForeignKey("influencers.influencer_id"),
        nullable=False
    )

    application_message = Column(
        Text,
        nullable=True
    )

    proposed_amount = Column(
        DECIMAL(10, 2),
        nullable=True
    )

    agreed_amount = Column(
        DECIMAL(10, 2),
        nullable=True
    )

    status = Column(
        Enum(
            "applied",
            "accepted",
            "rejected",
            "in_progress",
            "completed",
            "cancelled"
        ),
        server_default="applied",
        nullable=True
    )

    created_at = Column(
        TIMESTAMP,
        server_default=func.current_timestamp(),
        nullable=True
    )

    updated_at = Column(
        TIMESTAMP,
        server_default=func.current_timestamp(),
        server_onupdate=FetchedValue(),
        nullable=True
    )

    campaign = relationship(
        "Campaign",
        backref="collaborations"
    )

    influencer = relationship(
        "Influencer",
        backref="collaborations"
    )
