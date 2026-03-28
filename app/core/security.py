from datetime import datetime, timedelta, timezone
from passlib.hash import pbkdf2_sha256
from fastapi.security import HTTPBearer
from jose import jwt

from app.core.config import settings
from app.models.user import User

security = HTTPBearer()


def hash_password(password: str) -> str:
    """
    Hash a plaintext password using PBKDF2-SHA256.
    
    Args:
        password (str): The plaintext password to hash.
        
    Returns:
        str: The hashed password.
    """
    return pbkdf2_sha256.hash(password)


def verify_password(password: str, hashed: str) -> bool:
    """
    Verify a plaintext password against a hashed password.
    
    Args:
        password (str): The plaintext password to verify.
        hashed (str): The hashed password to compare against.

    Returns:
        bool: True if the password is correct, False otherwise.
    """
    return pbkdf2_sha256.verify(password, hashed)


def create_access_token(user: User) -> str:
    """
    Create a JWT access token for a given user.
    
    Args:
        user (User): The user for whom to create the access token.
        
    Returns:
        str: The generated JWT access token.
    """
    payload = {
        "sub": str(user.id),
        "email": user.email,
        "scope": "access_token",
        "exp": datetime.now(tz=timezone.utc) + timedelta(minutes=settings.access_token_expire_minutes)
    }

    access_token = jwt.encode(payload, settings.secret_key, algorithm="HS256")
    return access_token


def create_refresh_token(user: User) -> str:
    """
    Create a JWT refresh token for a given user.
    
    Args:
        user (User): The user for whom to create the refresh token.
        
    Returns:
        str: The generated JWT refresh token.
    """
    refresh_payload = {
        "sub": str(user.id),
        "email": user.email,
        "scope": "refresh_token",
        "exp": datetime.now(tz=timezone.utc) + timedelta(minutes=settings.refresh_token_expire_minutes)
    }

    refresh_token = jwt.encode(refresh_payload, settings.secret_key, algorithm="HS256")
    return refresh_token


def decode_token(token: str, expected_scope: str) -> dict:
    """
    Verify a JWT token and ensure it has the expected scope.
    
    Args:
        token (str): The JWT token to verify.
        expected_scope (str): The expected scope of the token (e.g., "access_token" or "refresh_token").
        
    Returns:
        dict: The decoded token payload if verification is successful.
        
    Raises:
        jwt.JWTError: If the token is invalid or does not have the expected scope.
    """
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=["HS256"])
        scope = payload.get("scope")

        if scope != expected_scope:
            raise jwt.JWTError("Invalid token scope")

        return payload
    except jwt.JWTError as e:
        raise jwt.JWTError(f"Token verification failed: {str(e)}")