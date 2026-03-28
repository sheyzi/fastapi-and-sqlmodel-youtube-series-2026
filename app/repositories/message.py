from collections.abc import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from .base import BaseRepository
from app.models import Message


class MessageRepository(BaseRepository):
    def __init__(self):
        super().__init__(Message)


    async def get_recent_messages(self, db: AsyncSession, chat_session_id: int, limit: int = 50):
        stmt = (
            select(self.model)
            .where(self.model.chat_session_id == chat_session_id)
            .order_by(self.model.created_at.desc()) 
            .limit(limit)
        )

        result = await db.execute(stmt)
        messages = result.scalars().all()

        return messages[::-1] # Reverse to return messages in chronological order (oldest first)
    

    async def stream_and_save_response(self, db: AsyncSession, chat_session_id: int, content_generator) -> AsyncGenerator[str, None]:
        """
        Stream response content and save it as a message in the database.
        """
        chunks: list[str] = []

        try:
            async for chunk in content_generator:
                chunks.append(chunk)
                yield chunk  # Yield the chunk to be sent to the client

        finally:
            full_content = ''.join(chunks).strip()

            if full_content:
                assistant_message = Message(
                    chat_session_id=chat_session_id,
                    role="assistant",
                    content=full_content
                )
                await self.create(db, assistant_message)



message_repository = MessageRepository()