
from pydantic import BaseModel, ConfigDict
from typing import Optional, Literal
from datetime import date, datetime
from decimal import Decimal


# Create Campaign
class CampaignCreate(BaseModel):

    title: str
    description: Optional[str] = None
    niche: str

    platform: Literal[
        "Instagram",
        "YouTube",
        "Facebook",
        "LinkedIn"
    ]

    budget_min: Optional[Decimal] = None
    budget_max: Optional[Decimal] = None

    requirements: Optional[str] = None

    start_date: Optional[date] = None
    end_date: Optional[date] = None


# Update Campaign
class CampaignUpdate(BaseModel):

    title: Optional[str] = None
    description: Optional[str] = None
    niche: Optional[str] = None

    platform: Optional[
        Literal[
            "Instagram",
            "YouTube",
            "Facebook",
            "LinkedIn"
        ]
    ] = None

    budget_min: Optional[Decimal] = None
    budget_max: Optional[Decimal] = None

    requirements: Optional[str] = None

    start_date: Optional[date] = None
    end_date: Optional[date] = None

    status: Optional[
        Literal[
            "draft",
            "active",
            "paused",
            "completed",
            "cancelled"
        ]
    ] = None


# Campaign Response
class CampaignResponse(BaseModel):

    campaign_id: int
    brand_id: int

    title: str
    description: Optional[str] = None
    niche: str
    platform: str

    budget_min: Optional[Decimal] = None
    budget_max: Optional[Decimal] = None

    requirements: Optional[str] = None

    start_date: Optional[date] = None
    end_date: Optional[date] = None

    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
