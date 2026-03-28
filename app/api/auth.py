import random
import string
from datetime import datetime, timedelta, timezone
from typing import Annotated
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from jose import jwt
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.core.config import settings
from app.models.auth import AuthToken, LoginRequest, PasswordResetConfirm, PasswordResetRequest, RefreshToken, RefreshTokenCreate
from app.models.shared import ResponseMessage
from app.repositories.user import user_repository
from app.repositories.refresh_token import refresh_token_repository
from app.core.security import create_access_token, create_refresh_token, decode_token, hash_password, verify_password
from app.services.email import send_password_reset_email

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
        "/login", 
        summary="User login", 
        response_model=AuthToken,
        responses={401: {"description": "Invalid email or password"}})
async def login(data: LoginRequest, db: Annotated[AsyncSession, Depends(get_db)]):
    """
    Generate access and refresh tokens for a user.
    """
    user = await user_repository.get_by_email(db, data.email)

    if not user or not verify_password(data.password, user.password):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    
    access_token = create_access_token(user)
    refresh_token = create_refresh_token(user)

    refresh_token_entry = RefreshToken(token=refresh_token, user_id=user.id)
    await refresh_token_repository.create(db, refresh_token_entry)

    return AuthToken(access_token=access_token, refresh_token=refresh_token, token_type="bearer")




@router.post("/refresh", summary="Refresh access token", response_model=AuthToken)
async def refresh_token(data: RefreshTokenCreate, db: Annotated[AsyncSession, Depends(get_db)]):
    """
    Refresh the access token using a valid refresh token.
    """

    error_response = HTTPException(status_code=401, detail="Invalid refresh token")

    try:
        payload = decode_token(data.token, "refresh_token")
        user_id = payload.get("sub")
        
        if user_id is None:
            raise error_response
        
        user = await user_repository.get_by_id(db, user_id)
        if not user:
            raise error_response
        

        refresh_token_entry = await refresh_token_repository.get_by_token(db, data.token)

        if not refresh_token_entry or refresh_token_entry.blacklisted:
            raise error_response
        
        refresh_token_entry.blacklisted = True
        await refresh_token_repository.update(db, refresh_token_entry.id, refresh_token_entry)
        
        access_token = create_access_token(user)
        refresh_token = create_refresh_token(user)

        new_refresh_token_entry = RefreshToken(token=refresh_token, user_id=user.id)
        await refresh_token_repository.create(db, new_refresh_token_entry)

        return AuthToken(access_token=access_token, refresh_token=refresh_token, token_type="bearer")
    except jwt.JWTError:
        raise error_response
    

@router.post("/logout", summary="Logout user", response_model=ResponseMessage)
async def logout(data: RefreshTokenCreate, db: Annotated[AsyncSession, Depends(get_db)]):
    """
    Logout the user by blacklisting the provided refresh token.
    """
    refresh_token_entry = await refresh_token_repository.get_by_token(db, data.token)

    if refresh_token_entry:
        refresh_token_entry.blacklisted = True
        await refresh_token_repository.update(db, refresh_token_entry.id, refresh_token_entry)

    return ResponseMessage(message="Logged out successfully")


@router.post("/request-password-reset", summary="Request password reset", response_model=ResponseMessage)
async def request_password_reset(data: PasswordResetRequest, db: Annotated[AsyncSession, Depends(get_db)], background_tasks: BackgroundTasks):
    """
    Request a password reset by generating an OTP and sending it via email.
    """
    user = await user_repository.get_by_email(db, data.email)

    if not user:
        return ResponseMessage(message="If an account with that email exists, a password reset OTP has been sent.")

    otp = ''.join(random.choices(string.digits, k=6))
    user.reset_otp = otp
    user.reset_otp_expires_at = datetime.now(tz=timezone.utc) + timedelta(minutes=settings.password_reset_token_expire_minutes)
    await user_repository.update(db, user.id, user)

    background_tasks.add_task(send_password_reset_email, user.email, otp)

    return ResponseMessage(message="If an account with that email exists, a password reset OTP has been sent.")


@router.post("/confirm-password-reset", summary="Confirm password reset", response_model=ResponseMessage)
async def confirm_password_reset(data: PasswordResetConfirm, db: Annotated[AsyncSession, Depends(get_db)]):
    """
    Confirm the password reset by validating the OTP and updating the user's password.
    """
    user = await user_repository.get_by_email(db, data.email)
    error_response = HTTPException(status_code=400, detail="Invalid OTP or OTP has expired")

    if not user or user.reset_otp != data.otp:
        raise error_response
    
    expires_at = user.reset_otp_expires_at

    if expires_at is None:
        raise error_response
    
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    
    if expires_at < datetime.now(tz=timezone.utc):
        raise error_response

    user.password = hash_password(data.new_password)
    user.reset_otp = None
    user.reset_otp_expires_at = None
    await user_repository.update(db, user.id, user)

    return ResponseMessage(message="Password reset successful")