
from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict


# 1. Create Collaboration Schema

class CollaborationCreate(BaseModel):

    campaign_id: int
    influencer_id: int
    application_message: Optional[str] = None
    proposed_amount: Optional[Decimal] = None


# 2. Update Collaboration Schema

class CollaborationUpdate(BaseModel):

    application_message: Optional[str] = None
    proposed_amount: Optional[Decimal] = None
    agreed_amount: Optional[Decimal] = None
    status: Optional[str] = None


# 3. Collaboration Response Schema

class CollaborationResponse(BaseModel):

    collaboration_id: int
    campaign_id: int
    influencer_id: int

    application_message: Optional[str] = None
    proposed_amount: Optional[Decimal] = None
    agreed_amount: Optional[Decimal] = None

    status: Optional[str] = None

    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
