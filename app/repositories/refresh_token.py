from sqlmodel import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.auth import RefreshToken
from app.repositories.base import BaseRepository


class RefreshTokenRepository(BaseRepository[RefreshToken]):
    def __init__(self):
        super().__init__(RefreshToken)


    async def get_by_token(self, db: AsyncSession, token: str) -> RefreshToken | None:
        stmt = select(self.model).where(self.model.token == token)
        result = await db.execute(stmt)
        return result.scalar_one_or_none()


refresh_token_repository = RefreshTokenRepository()