
from pydantic import BaseModel, EmailStr, ConfigDict
from typing import Literal
from datetime import datetime


# Registration
class UserCreate(BaseModel):

    name: str
    email: EmailStr
    password: str
    role: Literal["brand", "influencer"]


# Login
class UserLogin(BaseModel):

    email: EmailStr
    password: str


# Response
class UserResponse(BaseModel):

    user_id: int
    name: str
    email: EmailStr
    role: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
