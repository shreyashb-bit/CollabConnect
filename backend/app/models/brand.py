
from sqlalchemy import Column, Integer, String, Text, ForeignKey, TIMESTAMP
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class Brand(Base):

    __tablename__ = "brands"

    brand_id = Column(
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

    brand_name = Column(
        String(150),
        nullable=False
    )

    company_name = Column(
        String(150),
        nullable=True
    )

    website = Column(
        String(255),
        nullable=True
    )

    industry = Column(
        String(100),
        nullable=False
    )

    location = Column(
        String(150),
        nullable=False
    )

    description = Column(
        Text,
        nullable=True
    )

    logo_url = Column(
        String(255),
        nullable=True
    )

    created_at = Column(
        TIMESTAMP,
        server_default=func.current_timestamp(),
        nullable=True
    )

    user = relationship(
        "User",
        backref="brand_profile"
    )
