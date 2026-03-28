from jose import jwt
from typing import Annotated
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import security, decode_token
from app.core.db import async_session
from app.repositories.user import user_repository


async def get_db():
    """
    Dependency that provides a database session for each request.
    """
    async with async_session() as session:
        yield session


async def get_current_user(credentials: Annotated[HTTPAuthorizationCredentials, Depends(security)], db: Annotated[AsyncSession, Depends(get_db)]):
    """
    Placeholder for a dependency that retrieves the current authenticated user.
    In a real application, this would involve validating a token and fetching the user from the database.
    """
    token = credentials.credentials

    unauthorized_error = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    try:
        payload = decode_token(token, "access_token")
        
        user_id = payload.get("sub")
        if user_id is None:
            raise unauthorized_error
        
        user = await user_repository.get_by_id(db, user_id)
        if user is None:
            raise unauthorized_error

        return user
    except jwt.JWTError:
        raise unauthorized_error



class PaginationParams:
    def __init__(self, skip: int = 0, limit: int = 100):
        self.skip = skip
        self.limit = limit


PaginationDep = Annotated[PaginationParams, Depends(PaginationParams)]