"""
Authentication and user management endpoints.
Handles user registration, login, profile management, and password changes.
"""

from fastapi import APIRouter, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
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

security = HTTPBearer()


def get_current_user_id(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> int:

    token = credentials.credentials

    payload = verify_token(token)

    user_id = payload.get("user_id") or payload.get("sub")

    if not user_id:
        raise AuthenticationException("Invalid token")

    return int(user_id)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    responses={409: {"model": ErrorResponse}, 422: {"model": ErrorResponse}}
)
def register(
    request: UserRegisterRequest,
    db: Session = Depends(get_db)
):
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


@router.post(
    "/login",
    response_model=TokenResponse,
    responses={401: {"model": ErrorResponse}}
)
def login(
    request: UserLoginRequest,
    db: Session = Depends(get_db)
):
    user = UserService.authenticate_user(db, request.email, request.password)
    access_token = create_access_token({"user_id": user.id})
    refresh_token = create_refresh_token({"user_id": user.id})
    logger.info(f"User logged in: {user.email}")
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=60 * 60
    )


@router.get(
    "/me",
    response_model=UserResponse,
    responses={401: {"model": ErrorResponse}}
)
def get_current_user(
    user_id: int = Depends(get_current_user_id),
    db: Session = Depends(get_db)
):
    user = UserService.get_user_by_id(db, user_id)
    if not user:
        raise AuthenticationException("User not found")
    return user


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
    update_data = {}
    if request.first_name is not None:
        update_data["first_name"] = request.first_name
    if request.last_name is not None:
        update_data["last_name"] = request.last_name

    user = UserService.update_user(db, user_id, **update_data)
    logger.info(f"User profile updated: {user.id}")
    return user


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
    UserService.change_password(
        db=db,
        user_id=user_id,
        current_password=request.current_password,
        new_password=request.new_password
    )
    logger.info(f"Password changed for user: {user_id}")
    return {"status": "success", "message": "Password changed successfully"}