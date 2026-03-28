from sqlmodel import SQLModel
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.models import *  # noqa: F401, F403

DATABASE_URL = settings.database_url

engine = create_async_engine(DATABASE_URL)
async_session = sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


async def init_db():
    """
    Initialize the database by creating all tables.
    
    This function should be called at the startup of the application to ensure that
    the database schema is created before handling any requests.
    """
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)


