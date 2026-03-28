from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession

from .base import BaseRepository
from app.models import User, user


class UserRepository(BaseRepository[User]):
    def __init__(self):
        super().__init__(User)


    async def get_by_email(self, db: AsyncSession, email: str) -> User | None:
        stmt = select(self.model).where(self.model.email == email)
        result = await db.execute(stmt)
        return result.scalar_one_or_none()


user_repository = UserRepository()