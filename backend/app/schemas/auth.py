
from pydantic import BaseModel, EmailStr, Field


# 1. User Registration Schema

class RegisterSchema(BaseModel):

    name: str = Field(min_length=2, max_length=100)

    email: EmailStr

    password: str = Field(min_length=8)


# 2. User Login Schema

class LoginSchema(BaseModel):

    email: EmailStr

    password: str


# 3. Authentication Response Schema

class TokenSchema(BaseModel):

    access_token: str

    token_type: str = "bearer"
