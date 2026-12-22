
from sqlalchemy import (
    Column,
    Integer,
    BigInteger,
    String,
    Text,
    ForeignKey,
    DECIMAL,
    TIMESTAMP
)

from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class Influencer(Base):

    __tablename__ = "influencers"

    influencer_id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    user_id = Column(
        Integer,
        ForeignKey("users.user_id"),
        unique=True,
        nullable=False
    )

    username = Column(
        String(100),
        unique=True,
        nullable=False
    )

    bio = Column(
        Text,
        nullable=True
    )

    niche = Column(
        String(100),
        nullable=False
    )

    followers_count = Column(
        BigInteger,
        default=0,
        nullable=True
    )

    engagement_rate = Column(
        DECIMAL(5, 2),
        default=0.00,
        nullable=True
    )

    location = Column(
        String(150),
        nullable=False
    )

    profile_image = Column(
        String(255),
        nullable=True
    )

    average_reach = Column(
        BigInteger,
        default=0,
        nullable=True
    )

    pricing_per_post = Column(
        DECIMAL(10, 2),
        nullable=True
    )

    created_at = Column(
        TIMESTAMP,
        server_default=func.current_timestamp(),
        nullable=True
    )

    user = relationship(
        "User",
        backref="influencer_profile"
    )
