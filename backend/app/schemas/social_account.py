
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


# 1. Create Social Account Schema

class SocialAccountCreate(BaseModel):

    influencer_id: int
    platform: str
    username: str
    profile_url: Optional[str] = None
    followers_count: Optional[int] = 0


# 2. Update Social Account Schema

class SocialAccountUpdate(BaseModel):

    platform: Optional[str] = None
    username: Optional[str] = None
    profile_url: Optional[str] = None
    followers_count: Optional[int] = None
    is_verified: Optional[bool] = None


# 3. Social Account Response Schema

class SocialAccountResponse(BaseModel):

    social_id: int
    influencer_id: int

    platform: str
    username: str

    profile_url: Optional[str] = None
    followers_count: Optional[int] = None
    is_verified: Optional[bool] = None

    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
