
from sqlalchemy import (
    Column,
    Integer,
    String,
    DECIMAL,
    ForeignKey,
    TIMESTAMP,
    Enum
)
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.database import Base


class Payment(Base):

    __tablename__ = "payments"

    payment_id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    collaboration_id = Column(
        Integer,
        ForeignKey("collaborations.collaboration_id"),
        nullable=False
    )

    amount = Column(
        DECIMAL(10, 2),
        nullable=False
    )

    commission_amount = Column(
        DECIMAL(10, 2),
        nullable=False
    )

    influencer_amount = Column(
        DECIMAL(10, 2),
        nullable=False
    )

    payment_method = Column(
        Enum("UPI", "Card", "NetBanking", "Wallet"),
        nullable=True
    )

    transaction_id = Column(
        String(150),
        unique=True,
        nullable=True
    )

    status = Column(
        Enum("pending", "completed", "failed", "refunded"),
        nullable=True,
        server_default="pending"
    )

    payment_date = Column(
        TIMESTAMP,
        server_default=func.current_timestamp(),
        nullable=True
    )

    collaboration = relationship(
        "Collaboration",
        backref="payments"
    )
