"""
Activity management endpoints.
"""
from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_current_active_user
from app.database.connection import get_postgres_session
from app.models.user import User
import structlog

logger = structlog.get_logger()

router = APIRouter()


@router.get("/")
async def get_activities(
    skip: int = 0,
    limit: int = 20,
    location: str = None,
    category: str = None,
    db: AsyncSession = Depends(get_postgres_session)
) -> Any:
    """
    Get list of activities with optional filters.
    
    Args:
        skip: Number of activities to skip
        limit: Maximum activities to return
        location: Filter by location
        category: Filter by category
        db: Database session
        
    Returns:
        List of activities
    """
    # TODO: Implement activity retrieval from database
    sample_activities = [
        {
            "id": 1,
            "title": "Temple of the Sacred Tooth Relic",
            "description": "Visit Sri Lanka's most sacred Buddhist temple",
            "location": "Kandy",
            "category": "cultural",
            "price_range": "$3-5",
            "duration": "1-2 hours",
            "rating": 4.8,
            "images": []
        },
        {
            "id": 2,
            "title": "Sigiriya Rock Fortress",
            "description": "Ancient rock fortress with stunning views",
            "location": "Sigiriya", 
            "category": "historical",
            "price_range": "$30-40",
            "duration": "3-4 hours",
            "rating": 4.6,
            "images": []
        }
    ]
    
    return {
        "activities": sample_activities[skip:skip+limit],
        "total": len(sample_activities),
        "skip": skip,
        "limit": limit
    }


@router.get("/{activity_id}")
async def get_activity(
    activity_id: int,
    db: AsyncSession = Depends(get_postgres_session)
) -> Any:
    """Get activity by ID."""
    # TODO: Implement activity retrieval by ID
    if activity_id == 1:
        return {
            "id": 1,
            "title": "Temple of the Sacred Tooth Relic",
            "description": "Visit Sri Lanka's most sacred Buddhist temple in Kandy, housing a relic of Buddha's tooth. Experience daily ceremonies and explore the beautiful royal palace complex.",
            "location": "Kandy",
            "category": "cultural",
            "price_range": "$3-5",
            "duration": "1-2 hours",
            "rating": 4.8,
            "reviews_count": 1205,
            "images": [],
            "what_included": ["Temple entrance", "Audio guide", "Cultural briefing"],
            "what_to_bring": ["Modest clothing", "Camera", "Respectful attitude"],
            "meeting_point": "Temple entrance gate",
            "cancellation_policy": "Free cancellation up to 24 hours",
            "host": {
                "name": "Dharma Cultural Tours",
                "rating": 4.9,
                "experience_years": 10
            }
        }
    
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Activity not found"
    )


@router.get("/nearby/{location}")
async def get_nearby_activities(
    location: str,
    radius_km: int = 10,
    limit: int = 20,
    db: AsyncSession = Depends(get_postgres_session)
) -> Any:
    """Get activities near a specific location."""
    # TODO: Implement geospatial activity search
    return {
        "location": location,
        "radius_km": radius_km,
        "activities": [],
        "message": "Nearby activities feature coming soon!"
    }


@router.get("/categories/")
async def get_activity_categories() -> Any:
    """Get list of activity categories."""
    return {
        "categories": [
            {"id": "cultural", "name": "Cultural Experiences", "count": 45},
            {"id": "adventure", "name": "Adventure Activities", "count": 32},
            {"id": "culinary", "name": "Food & Cooking", "count": 28},
            {"id": "historical", "name": "Historical Sites", "count": 22},
            {"id": "nature", "name": "Nature & Wildlife", "count": 38},
            {"id": "wellness", "name": "Wellness & Spa", "count": 15},
            {"id": "photography", "name": "Photography Tours", "count": 12}
        ]
    }


@router.post("/")
async def create_activity(
    activity_data: dict,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_postgres_session)
) -> Any:
    """Create new activity (host only)."""
    # TODO: Implement activity creation
    return {
        "message": "Activity creation feature coming soon!",
        "data": activity_data
    }