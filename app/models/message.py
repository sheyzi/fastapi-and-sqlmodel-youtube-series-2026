from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship, SQLModel

from app.models.mixins import TimestampMixin

if TYPE_CHECKING:
    from app.models.chat_session import ChatSession

class MessageBase(SQLModel):
    content: str


class Message(TimestampMixin, MessageBase, table=True):
    id: int | None = Field(default=None, primary_key=True)
    chat_session_id: int = Field(index=True, nullable=False, foreign_key="chatsession.id", ondelete="CASCADE")
    chat_session: "ChatSession" = Relationship(back_populates="messages")
    role: str = Field(nullable=False)  # "user" or "assistant"

class MessageCreate(MessageBase):
    pass


class MessageRead(TimestampMixin, MessageBase):
    id: int
    chat_session_id: int
    role: str