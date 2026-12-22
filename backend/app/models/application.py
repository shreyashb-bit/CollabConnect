
from datetime import datetime

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from app.database import Base


class Application(Base):

    __tablename__ = "applications"

    application_id = Column(Integer, primary_key=True, index=True)

    campaign_id = Column(
        Integer,
        ForeignKey("campaigns.campaign_id"),
        nullable=False
    )

    influencer_id = Column(
        Integer,
        ForeignKey("users.user_id"),
        nullable=False
    )

    proposal = Column(Text, nullable=True)

    proposed_rate = Column(Integer, nullable=True)

    status = Column(String(50), default="pending")

    created_at = Column(DateTime, default=datetime.utcnow)
