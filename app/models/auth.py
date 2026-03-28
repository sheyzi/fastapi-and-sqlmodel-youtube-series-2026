from typing import TYPE_CHECKING

from pydantic import EmailStr, field_validator
from sqlmodel import Relationship, SQLModel, Field

from app.utils.validators import validate_strong_password


if TYPE_CHECKING:
    from .user import User


class AuthToken(SQLModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class LoginRequest(SQLModel):
    email: EmailStr
    password: str



###############################
# Refresh Token Models
###############################

class RefreshTokenBase(SQLModel):
    token: str 


class RefreshToken(RefreshTokenBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", nullable=False, ondelete="CASCADE")
    user: "User" = Relationship(back_populates="refresh_tokens")
    blacklisted: bool = Field(default=False)

class RefreshTokenCreate(RefreshTokenBase):
    pass


###############################
# Password Reset Models
###############################

class PasswordResetRequest(SQLModel):
    email: EmailStr


class PasswordResetConfirm(SQLModel):
    email: EmailStr
    otp: str
    new_password: str

    @field_validator("new_password")
    def validate_new_password(cls, value):
        return validate_strong_password(value)