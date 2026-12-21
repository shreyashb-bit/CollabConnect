
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


# 1. Create Application Schema

class ApplicationCreate(BaseModel):

    campaign_id: int
    proposal: Optional[str] = None
    proposed_rate: Optional[int] = None


# 2. Update Application Schema

class ApplicationUpdate(BaseModel):

    proposal: Optional[str] = None
    proposed_rate: Optional[int] = None
    status: Optional[str] = None


# 3. Application Response Schema

class ApplicationResponse(BaseModel):

    application_id: int
    campaign_id: int
    influencer_id: int
    proposal: Optional[str] = None
    proposed_rate: Optional[int] = None
    status: Optional[str] = None
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
