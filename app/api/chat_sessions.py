from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from websockets import route

from app.api.deps import PaginationDep, get_current_user, get_db
from app.models.chat_session import ChatSession, ChatSessionRead, ChatSessionCreate, ChatSessionUpdate
from app.models.user import User
from app.repositories.chat_session import chat_session_repository
from app.repositories.document import document_repository
from app.services.llm import generate_session_title


router = APIRouter(prefix="/sessions", tags=["Chat Sessions"])



@router.get("/", response_model=list[ChatSessionRead])
async def get_user_chat_sessions(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    pagination: PaginationDep
):
    """Get all chat sessions for the current user."""
    return await chat_session_repository.get_all(
        db,
        filters={"user_id": current_user.id},
        limit=pagination.limit,
        skip=pagination.skip
    )


@router.post("/", response_model=ChatSessionRead, status_code=status.HTTP_201_CREATED)
async def create_chat_session(
    chat_session_create: ChatSessionCreate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """
    Create a new chat session for the current user.
    
    If an initial message is provided and the title is not set or is the default "New Chat",
    a title will be generated based on the initial message.
    """
    
    document = await document_repository.get_by_id(db, chat_session_create.document_id)

    if not document:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")
    
    if document.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Unauthorized access to document")
    
    
    if chat_session_create.initial_message and (not chat_session_create.title or chat_session_create.title == "New Chat"):
        generated_title = await generate_session_title(chat_session_create.initial_message)
        chat_session_create.title = generated_title

    


    chat_session = ChatSession(
        **chat_session_create.model_dump(exclude={"initial_message"}),
        user_id=current_user.id,
    )

    return await chat_session_repository.create(db, chat_session)


@router.get("/{session_id}", response_model=ChatSessionRead)
async def get_chat_session(
    session_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Get a specific chat session by ID, ensuring it belongs to the current user."""
    chat_session = await chat_session_repository.get_by_id(db, session_id)
    if not chat_session or chat_session.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat session not found")
    return chat_session


@router.delete("/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_chat_session(
    session_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Delete a specific chat session by ID, ensuring it belongs to the current user."""
    chat_session = await chat_session_repository.get_by_id(db, session_id)
    if not chat_session or chat_session.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat session not found")
    await chat_session_repository.delete(db, chat_session.id)


@router.put("/{session_id}", response_model=ChatSessionRead)
async def update_chat_session(
    session_id: int,
    chat_session_update: ChatSessionUpdate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Rename a specific chat session by ID, ensuring it belongs to the current user."""
    chat_session = await chat_session_repository.get_by_id(db, session_id)

    if not chat_session or chat_session.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat session not found")

    chat_session.title = chat_session_update.title or chat_session.title

    return await chat_session_repository.update(db, chat_session.id, chat_session)