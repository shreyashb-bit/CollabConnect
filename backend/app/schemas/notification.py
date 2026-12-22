
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


# 1. Create Notification Schema

class NotificationCreate(BaseModel):

    user_id: int
    title: str
    message: str
    notification_type: Optional[str] = "system"


# 2. Update Notification Schema

class NotificationUpdate(BaseModel):

    is_read: Optional[bool] = None


# 3. Notification Response Schema

class NotificationResponse(BaseModel):

    notification_id: int
    user_id: int

    title: str
    message: str

    notification_type: Optional[str] = None
    is_read: Optional[bool] = None

    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
