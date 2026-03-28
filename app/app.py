from contextlib import asynccontextmanager
from fastapi import FastAPI

from .api import configure_api
from .core.config import settings

@asynccontextmanager
async def lifespan(app: FastAPI):
    from .core.db import init_db
    await init_db()
    yield

def create_app() -> FastAPI:
    """
    Create and configure the FastAPI application.
    """
    app = FastAPI(
        title=settings.title,
        docs_url=settings.docs_url,
        lifespan=lifespan
    )
    configure_api(app)
    return app


app = create_app()