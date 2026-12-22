
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


# 1. Create Verification Schema

class VerificationCreate(BaseModel):

    social_id: int
    verification_method: Optional[str] = "manual"
    proof_url: Optional[str] = None


# 2. Update Verification Schema

class VerificationUpdate(BaseModel):

    status: Optional[str] = None
    rejection_reason: Optional[str] = None


# 3. Verification Response Schema

class VerificationResponse(BaseModel):

    verification_id: int
    social_id: int

    verification_method: Optional[str] = None
    proof_url: Optional[str] = None

    status: Optional[str] = None
    reviewed_by: Optional[int] = None

    submitted_at: Optional[datetime] = None
    reviewed_at: Optional[datetime] = None

    rejection_reason: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)
