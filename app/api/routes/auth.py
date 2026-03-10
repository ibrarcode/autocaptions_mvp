"""
Authentication and user management endpoints.
Handles user registration, login, profile management, and password changes.
"""

from fastapi import APIRouter, Depends, Header, status
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.schemas.schemas import (
    UserRegisterRequest, UserLoginRequest, UserResponse,
    UserUpdateRequest, UserChangePasswordRequest, TokenResponse,
    ErrorResponse
)
from app.services.db_service import UserService
from app.core.security import create_access_token, create_refresh_token, verify_token
from app.core.exceptions import AuthenticationException
from app.core.logging import logger

router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])

# =========================================================
# Helper: Extract user_id from Authorization header
# =========================================================

def get_current_user_id(authorization: str = Header(None)) -> int:
    """
    Extract user ID from Authorization header.
    Expected format: Bearer <token>
    """
    if not authorization:
        raise AuthenticationException("No authorization token provided")

    if not authorization.startswith("Bearer "):
        raise AuthenticationException("Invalid authorization format")

    token = authorization[len("Bearer "):]

    try:
        payload = verify_token(token)
        user_id = payload.get("user_id") or payload.get("sub")

        if not user_id:
            raise AuthenticationException("Invalid token payload")

        return int(user_id)
    except Exception as e:
        logger.error(f"Token verification failed: {e}")
        raise AuthenticationException("Invalid or expired token")

# =========================================================
# Register
# =========================================================

@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        409: {"model": ErrorResponse},
        422: {"model": ErrorResponse}
    }
)
def register(
    request: UserRegisterRequest,
    db: Session = Depends(get_db)
):
    """Register a new user."""
    user = UserService.create_user(
        db=db,
        username=request.username,
        email=request.email,
        password=request.password,
        first_name=request.first_name,
        last_name=request.last_name
    )
    logger.info(f"New user registered: {user.username}")
    return user

# =========================================================
# Login
# =========================================================

@router.post(
    "/login",
    response_model=TokenResponse,
    responses={401: {"model": ErrorResponse}}
)
def login(
    request: UserLoginRequest,
    db: Session = Depends(get_db)
):
    """Authenticate user and return access/refresh tokens."""
    user = UserService.authenticate_user(db, request.email, request.password)

    access_token = create_access_token({"user_id": user.id})
    refresh_token = create_refresh_token({"user_id": user.id})

    logger.info(f"User logged in: {user.email}")

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=60 * 60  # 1 hour
    )

# =========================================================
# Get current user profile
# =========================================================

@router.get(
    "/me",
    response_model=UserResponse,
    responses={401: {"model": ErrorResponse}}
)
def get_current_user(
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Get current user profile."""
    user = UserService.get_user_by_id(db, user_id)
    if not user:
        raise AuthenticationException("User not found")
    return user

# =========================================================
# Update current user
# =========================================================

@router.put(
    "/me",
    response_model=UserResponse,
    responses={401: {"model": ErrorResponse}}
)
def update_current_user(
    request: UserUpdateRequest,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Update current user profile."""
    update_data = {}
    if request.first_name is not None:
        update_data["first_name"] = request.first_name
    if request.last_name is not None:
        update_data["last_name"] = request.last_name

    user = UserService.update_user(db, user_id, **update_data)
    logger.info(f"User profile updated: {user.id}")
    return user

# =========================================================
# Change password
# =========================================================

@router.post(
    "/change-password",
    status_code=status.HTTP_200_OK,
    responses={401: {"model": ErrorResponse}}
)
def change_password(
    request: UserChangePasswordRequest,
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    """Change user password."""
    UserService.change_password(
        db=db,
        user_id=user_id,
        current_password=request.current_password,
        new_password=request.new_password
    )
    logger.info(f"Password changed for user: {user_id}")
    return {"status": "success", "message": "Password changed successfully"}