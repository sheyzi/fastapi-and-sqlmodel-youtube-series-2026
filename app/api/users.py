from typing import Annotated
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import get_db, get_current_user
from app.models.user import UserCreate, UserRead, User
from app.repositories.user import user_repository
from app.core.security import hash_password


router = APIRouter(prefix="/users", tags=["users"])


@router.post("/", 
             summary="Create a new user", 
             response_model=UserRead, 
             status_code=status.HTTP_201_CREATED, 
             responses={status.HTTP_409_CONFLICT: {"description": "User with this email already exists"}})
async def create_user(data: UserCreate, db: Annotated[AsyncSession, Depends(get_db)]):
    """
    Create a new user with the provided email and password.
    """
    user_exists = await user_repository.get_by_email(db, data.email)
    if user_exists:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User with this email already exists")

    user = User(**data.model_dump())
    user.password = hash_password(data.password)

    await user_repository.create(db, user)

    return user



@router.get("/me", response_model=UserRead)
async def me(user: Annotated[User, Depends(get_current_user)]):
    """
    Placeholder for an endpoint that retrieves the current authenticated user's information.
    In a real application, this would involve validating a token and fetching the user from the database.
    """
    # Implement token validation and user retrieval logic here
    return user