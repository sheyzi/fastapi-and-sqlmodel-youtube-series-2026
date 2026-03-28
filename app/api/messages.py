from typing import Annotated
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.message import Message, MessageCreate, MessageRead
from app.api.deps import PaginationDep, get_db, get_current_user
from app.repositories.message import message_repository
from app.repositories.chat_session import chat_session_repository
from app.models import User
from app.services.llm import generate_response_stream



router = APIRouter(
    prefix="/{chat_session_id}/messages",
    tags=["messages"],
    responses={404: {"description": "Not found"}, 403: {"description": "Forbidden"}},
)



async def validate_chat_session_access(db: AsyncSession, chat_session_id: int, user: User):
    chat_session = await chat_session_repository.get_by_id(db, chat_session_id)
    if not chat_session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat session not found")
    if chat_session.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Unauthorized access to chat session")
    return chat_session







@router.post("/", response_class=StreamingResponse)
async def chat_with_document(
    chat_session_id: int, 
    message: MessageCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)]
):
    """
    Endpoint to send a message in a chat session. The message will be processed and a response will be streamed back to the client.
    """

    chat_session = await validate_chat_session_access(db, chat_session_id, current_user)

    user_message = Message(
        chat_session_id=chat_session_id,
        role="user",
        content=message.content
    )

    await message_repository.create(db, user_message)

    history = await message_repository.get_recent_messages(db, chat_session_id)
    generator = generate_response_stream(
        user_message=message.content,
        document_context=chat_session.document.extracted_text,
        chat_history=history
    )

    wrapped_generator = message_repository.stream_and_save_response(db, chat_session_id, generator)



    return StreamingResponse(wrapped_generator, media_type="text/plain")



@router.get("/", response_model=list[MessageRead])
async def get_messages(
    chat_session_id: int, 
    db: Annotated[AsyncSession, Depends(get_db)], 
    current_user: Annotated[User, Depends(get_current_user)],
    pagination: PaginationDep
):
    """
    Retrieve messages for a specific chat session.
    """

    await validate_chat_session_access(db, chat_session_id, current_user)

    messages = await message_repository.get_all(
        db,
        filters={"chat_session_id": chat_session_id},
        limit=pagination.limit,
        skip=pagination.skip
    )
    return messages
