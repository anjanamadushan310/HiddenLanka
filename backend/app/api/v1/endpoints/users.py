"""
User management endpoints.
"""
from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_active_user, get_current_superuser
from app.database.connection import get_postgres_session
from app.schemas.user import User, UserUpdate, UserProfile, UserPreferences
from app.services.user_service import UserService
import structlog

logger = structlog.get_logger()

router = APIRouter()


@router.get("/me", response_model=UserProfile)
async def get_current_user_profile(
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Get current user's profile."""
    return UserProfile(
        id=current_user.id,
        email=current_user.email,
        first_name=current_user.first_name,
        last_name=current_user.last_name,
        phone=current_user.phone,
        bio=current_user.bio,
        location=current_user.location,
        travel_style=current_user.travel_style,
        interests=current_user.interests.split(",") if current_user.interests else [],
        is_active=current_user.is_active,
        created_at=current_user.created_at
    )


@router.put("/me", response_model=UserProfile)
async def update_current_user(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_postgres_session)
) -> Any:
    """Update current user's profile."""
    user_service = UserService(db)
    
    updated_user = await user_service.update_user(current_user.id, user_update)
    if not updated_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return UserProfile(
        id=updated_user.id,
        email=updated_user.email,
        first_name=updated_user.first_name,
        last_name=updated_user.last_name,
        phone=updated_user.phone,
        bio=updated_user.bio,
        location=updated_user.location,
        travel_style=updated_user.travel_style,
        interests=updated_user.interests.split(",") if updated_user.interests else [],
        is_active=updated_user.is_active,
        created_at=updated_user.created_at
    )


@router.get("/preferences", response_model=UserPreferences)
async def get_user_preferences(
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """Get user's travel preferences."""
    return UserPreferences(
        travel_style=current_user.travel_style,
        interests=current_user.interests.split(",") if current_user.interests else [],
        budget_range="moderate",  # TODO: Add to user model
        group_size="2",  # TODO: Add to user model
        activity_types=[],  # TODO: Add to user model
        cultural_interests=[]  # TODO: Add to user model
    )


@router.put("/preferences")
async def update_user_preferences(
    preferences: UserPreferences,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_postgres_session)
) -> Any:
    """Update user's travel preferences."""
    user_service = UserService(db)
    
    # Convert preferences to update format
    preferences_dict = {
        "travel_style": preferences.travel_style,
        "interests": preferences.interests
    }
    
    updated_user = await user_service.update_preferences(
        current_user.id, 
        preferences_dict
    )
    
    if not updated_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return {"message": "Preferences updated successfully"}


# Admin endpoints
@router.get("/", response_model=List[User])
async def get_users(
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_superuser),
    db: AsyncSession = Depends(get_postgres_session)
) -> Any:
    """Get list of users (admin only)."""
    user_service = UserService(db)
    users = await user_service.get_users(skip=skip, limit=limit)
    return users


@router.get("/{user_id}", response_model=User)
async def get_user_by_id(
    user_id: int,
    current_user: User = Depends(get_current_superuser),
    db: AsyncSession = Depends(get_postgres_session)
) -> Any:
    """Get user by ID (admin only)."""
    user_service = UserService(db)
    user = await user_service.get_by_id(user_id)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return user