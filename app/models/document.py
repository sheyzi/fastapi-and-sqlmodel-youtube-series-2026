from enum import Enum
from typing import TYPE_CHECKING

from sqlmodel import SQLModel, Field, Relationship
from sqlalchemy import Enum as SAEnum

from app.models.mixins import TimestampMixin

if TYPE_CHECKING:
    from app.models.chat_session import ChatSession
    from app.models.user import User


class StatusEnum(str, Enum):
    PENDING = "PENDING"
    PROCESSED = "PROCESSED"
    FAILED = "FAILED"


class DocumentBase(SQLModel):
    filename: str
    file_path: str
    user_id: int = Field(foreign_key="user.id", index=True, nullable=False, ondelete="CASCADE")
    status: StatusEnum = Field(
        default=StatusEnum.PENDING,
        sa_type=SAEnum(StatusEnum, name="status_enum", native_enum=False),
        sa_column_kwargs={"nullable": False, "server_default": StatusEnum.PENDING.value},
    )

class Document(TimestampMixin, DocumentBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    user: "User" = Relationship(back_populates="documents")
    extracted_text: str | None = Field(default=None, nullable=True)
    chat_sessions: list["ChatSession"] = Relationship(back_populates="document", cascade_delete=True)


class DocumentRead(TimestampMixin, DocumentBase):
    id: int
    

class DocumentUpdate(SQLModel):
    filename: str | None = None

