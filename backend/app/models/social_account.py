
from sqlalchemy import (
    Column,
    Integer,
    String,
    BigInteger,
    Boolean,
    ForeignKey,
    Enum,
    TIMESTAMP
)

from sqlalchemy.sql import func

from app.database import Base


class SocialAccount(Base):

    __tablename__ = "social_accounts"

    social_id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    influencer_id = Column(
        Integer,
        ForeignKey("influencers.influencer_id"),
        nullable=False
    )

    platform = Column(
        Enum("Instagram", "YouTube", "Facebook", "LinkedIn"),
        nullable=False
    )

    username = Column(
        String(100),
        nullable=False
    )

    profile_url = Column(
        String(255),
        nullable=True
    )

    followers_count = Column(
        BigInteger,
        server_default="0",
        nullable=True
    )

    is_verified = Column(
        Boolean,
        server_default="0",
        nullable=True
    )

    created_at = Column(
        TIMESTAMP,
        server_default=func.current_timestamp(),
        nullable=True
    )
