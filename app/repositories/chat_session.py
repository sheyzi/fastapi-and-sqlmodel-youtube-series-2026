from sqlmodel import select
from sqlalchemy.orm import joinedload
from sqlalchemy.ext.asyncio import AsyncSession

from .base import BaseRepository
from app.models.chat_session import ChatSession


class ChatSessionRepository(BaseRepository[ChatSession]):
    def __init__(self):
        super().__init__(ChatSession)


    async def get_by_id(self, db: AsyncSession, id: int) -> ChatSession | None:
        statement = select(self.model).where(self.model.id == id).options(joinedload(self.model.document))
        result = (await db.execute(statement)).scalar_one_or_none()
        return result



chat_session_repository = ChatSessionRepository()