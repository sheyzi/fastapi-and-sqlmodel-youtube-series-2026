from typing import TYPE_CHECKING

from sqlmodel import Relationship, SQLModel, Field

from app.models.message import Message
from app.models.mixins import TimestampMixin


if TYPE_CHECKING:
    from app.models.document import Document
    from app.models.user import User


class ChatSessionBase(SQLModel):
    title: str | None = Field(default="New Chat")
    document_id: int = Field(index=True, nullable=False, foreign_key="document.id", ondelete="CASCADE")


class ChatSession(TimestampMixin, ChatSessionBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    document: "Document" = Relationship(back_populates="chat_sessions")
    user_id: int = Field(index=True, nullable=False, foreign_key="user.id", ondelete="CASCADE")
    user: "User" = Relationship(back_populates="chat_sessions")
    messages: list["Message"] = Relationship(back_populates="chat_session", cascade_delete=True)

class ChatSessionCreate(ChatSessionBase):
    initial_message: str | None = None


class ChatSessionRead(TimestampMixin, ChatSessionBase):
    id: int
    user_id: int


class ChatSessionUpdate(SQLModel):
    title: str | None = None