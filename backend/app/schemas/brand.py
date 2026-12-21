
from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime


# Create Brand Profile
class BrandCreate(BaseModel):

    brand_name: str
    company_name: Optional[str] = None
    website: Optional[str] = None
    industry: str
    location: str
    description: Optional[str] = None
    logo_url: Optional[str] = None


# Update Brand Profile
class BrandUpdate(BaseModel):

    brand_name: Optional[str] = None
    company_name: Optional[str] = None
    website: Optional[str] = None
    industry: Optional[str] = None
    location: Optional[str] = None
    description: Optional[str] = None
    logo_url: Optional[str] = None


# Brand Response
class BrandResponse(BaseModel):

    brand_id: int
    user_id: int
    brand_name: str
    company_name: Optional[str] = None
    website: Optional[str] = None
    industry: str
    location: str
    description: Optional[str] = None
    logo_url: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
