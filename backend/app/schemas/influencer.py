
from pydantic import BaseModel, ConfigDict
from typing import Optional
from decimal import Decimal


# Create Influencer Profile
class InfluencerCreate(BaseModel):

    username: str
    bio: Optional[str] = None
    niche: Optional[str] = None
    followers_count: int = 0
    engagement_rate: Decimal = Decimal("0.00")
    location: Optional[str] = None


# Update Influencer Profile
class InfluencerUpdate(BaseModel):

    username: Optional[str] = None
    bio: Optional[str] = None
    niche: Optional[str] = None
    followers_count: Optional[int] = None
    engagement_rate: Optional[Decimal] = None
    location: Optional[str] = None


# Influencer Response
class InfluencerResponse(BaseModel):

    influencer_id: int
    user_id: int
    username: str
    bio: Optional[str] = None
    niche: Optional[str] = None
    followers_count: int
    engagement_rate: Decimal
    location: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)
