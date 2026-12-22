
from pydantic import BaseModel, ConfigDict
from typing import Optional, Literal
from decimal import Decimal
from datetime import datetime


# Create Payment
class PaymentCreate(BaseModel):

    collaboration_id: int
    amount: Decimal

    payment_method: Literal[
        "upi",
        "card",
        "net_banking"
    ]


# Payment Response
class PaymentResponse(BaseModel):

    payment_id: int
    collaboration_id: int
    amount: Decimal
    payment_method: str
    payment_status: str
    transaction_id: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
