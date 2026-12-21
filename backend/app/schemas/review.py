
from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


# 1. Create Review Schema

class ReviewCreate(BaseModel):

    collaboration_id: int
    reviewed_user_id: int

    rating: Decimal = Field(ge=1, le=5)
    comment: Optional[str] = None


# 2. Update Review Schema

class ReviewUpdate(BaseModel):

    rating: Optional[Decimal] = Field(
        default=None,
        ge=1,
        le=5
    )

    comment: Optional[str] = None


# 3. Review Response Schema

class ReviewResponse(BaseModel):

    review_id: int
    collaboration_id: int
    reviewer_user_id: int
    reviewed_user_id: int

    rating: Decimal
    comment: Optional[str] = None

    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
