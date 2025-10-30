"""
User Pydantic schemas for API serialization.
"""
from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, EmailStr


class UserBase(BaseModel):
    """Base user schema with common fields."""
    email: EmailStr
    first_name: str
    last_name: str
    phone: Optional[str] = None
    bio: Optional[str] = None
    location: Optional[str] = None
    travel_style: Optional[str] = None
    interests: Optional[str] = None


class UserCreate(UserBase):
    """Schema for creating a new user."""
    password: str


class UserUpdate(BaseModel):
    """Schema for updating user information."""
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    bio: Optional[str] = None
    location: Optional[str] = None
    travel_style: Optional[str] = None
    interests: Optional[str] = None


class UserInDBBase(UserBase):
    """Base schema for user in database."""
    id: int
    is_active: bool
    is_superuser: bool
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class User(UserInDBBase):
    """User schema for API responses."""
    pass


class UserInDB(UserInDBBase):
    """User schema including hashed password (internal use only)."""
    hashed_password: str


class UserProfile(BaseModel):
    """Detailed user profile schema."""
    id: int
    email: str
    first_name: str
    last_name: str
    phone: Optional[str] = None
    bio: Optional[str] = None
    location: Optional[str] = None
    travel_style: Optional[str] = None
    interests: List[str] = []
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class UserPreferences(BaseModel):
    """User travel preferences schema."""
    travel_style: Optional[str] = None
    interests: List[str] = []
    budget_range: Optional[str] = None
    group_size: Optional[str] = None
    activity_types: List[str] = []
    cultural_interests: List[str] = []