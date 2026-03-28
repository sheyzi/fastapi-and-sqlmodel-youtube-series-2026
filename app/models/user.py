from datetime import datetime
from typing import TYPE_CHECKING
from pydantic import EmailStr, field_validator
from sqlmodel import Relationship, SQLModel, Field
from sqlalchemy import DateTime

from app.models.mixins import TimestampMixin
from app.utils.validators import validate_strong_password


if TYPE_CHECKING:
    from .chat_session import ChatSession
    from .document import Document
    from .auth import RefreshToken



class UserBase(SQLModel):
    name: str
    email: EmailStr = Field(unique=True, index=True)



class User(TimestampMixin, UserBase, table=True):
    id: int | None = Field(default=None, primary_key=True, index=True)
    password: str
    documents: list["Document"] = Relationship(back_populates="user", cascade_delete=True)
    chat_sessions: list["ChatSession"] = Relationship(back_populates="user", cascade_delete=True)
    refresh_tokens: list["RefreshToken"] = Relationship(back_populates="user", cascade_delete=True)

    reset_otp: str | None = Field(default=None, index=True)
    reset_otp_expires_at: datetime | None = Field(default=None, sa_type=DateTime(timezone=True), index=True)

class UserCreate(UserBase):
    password: str

    @field_validator("password")
    def validate_password(cls, value):
        return validate_strong_password(value)


class UserRead(TimestampMixin, UserBase):
    id: int