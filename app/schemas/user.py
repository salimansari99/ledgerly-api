from pydantic import BaseModel, Field, ConfigDict, EmailStr
from datetime import datetime


class UserRequestDto(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    hashed_password: str = Field(..., min_length=8)


class UserResponseDto(BaseModel):
    id: int
    username: str
    email: EmailStr
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class UserListResponseDto(BaseModel):
    users: list[UserResponseDto]


# authentication schemas
class LoginRequestDto(BaseModel):
    email: EmailStr = Field(..., description="Email id of user")
    password: str = Field(..., description="Password of the user")

class LoginResponseDto(BaseModel):
    access_token: str
    user: UserResponseDto
