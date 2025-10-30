"""
Search endpoints for activity discovery.
"""
from typing import Any, List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.connection import get_postgres_session
import structlog

logger = structlog.get_logger()

router = APIRouter()


@router.get("/activities")
async def search_activities(
    q: str = Query(..., description="Search query"),
    location: str = Query(None, description="Filter by location"),
    category: str = Query(None, description="Filter by category"),
    min_rating: float = Query(None, ge=0, le=5, description="Minimum rating filter"),
    max_price: int = Query(None, ge=0, description="Maximum price filter"),
    skip: int = Query(0, ge=0, description="Number of results to skip"),
    limit: int = Query(20, ge=1, le=100, description="Maximum results to return"),
    db: AsyncSession = Depends(get_postgres_session)
) -> Any:
    """
    Search activities with full-text search and filters.
    
    Args:
        q: Search query string
        location: Location filter
        category: Activity category filter
        min_rating: Minimum rating filter
        max_price: Maximum price filter
        skip: Pagination offset
        limit: Maximum results
        db: Database session
        
    Returns:
        Search results with facets and suggestions
    """
    # TODO: Implement Elasticsearch integration
    # For now, return sample search results
    
    sample_results = [
        {
            "id": 1,
            "title": "Traditional Cooking Class in Colombo",
            "description": "Learn to cook authentic Sri Lankan dishes",
            "location": "Colombo",
            "category": "culinary",
            "rating": 4.7,
            "price": "$35",
            "duration": "4 hours",
            "highlight": "Learn to cook authentic <em>Sri Lankan</em> dishes",
            "relevance_score": 0.95
        },
        {
            "id": 2,
            "title": "Cultural Temple Tour in Kandy",
            "description": "Visit sacred Buddhist temples and learn about traditions",
            "location": "Kandy", 
            "category": "cultural",
            "rating": 4.8,
            "price": "$25",
            "duration": "3 hours",
            "highlight": "Visit sacred Buddhist <em>temples</em> and learn about traditions",
            "relevance_score": 0.87
        }
    ]
    
    # Filter results based on query parameters
    filtered_results = []
    for result in sample_results:
        if location and location.lower() not in result["location"].lower():
            continue
        if category and category != result["category"]:
            continue
        if min_rating and result["rating"] < min_rating:
            continue
        
        filtered_results.append(result)
    
    # Apply pagination
    paginated_results = filtered_results[skip:skip+limit]
    
    return {
        "query": q,
        "results": paginated_results,
        "total_results": len(filtered_results),
        "facets": {
            "locations": [
                {"name": "Colombo", "count": 25},
                {"name": "Kandy", "count": 18},
                {"name": "Galle", "count": 12},
                {"name": "Ella", "count": 8}
            ],
            "categories": [
                {"name": "cultural", "count": 45},
                {"name": "culinary", "count": 32},
                {"name": "adventure", "count": 28},
                {"name": "historical", "count": 22}
            ],
            "price_ranges": [
                {"range": "$0-25", "count": 35},
                {"range": "$26-50", "count": 28},
                {"range": "$51-100", "count": 15},
                {"range": "$100+", "count": 8}
            ]
        },
        "suggestions": [
            "Did you mean: temple tours?",
            "Try searching: cultural activities kandy",
            "Popular: cooking classes colombo"
        ]
    }


@router.get("/suggestions")
async def get_search_suggestions(
    q: str = Query(..., min_length=1, description="Partial search query"),
    limit: int = Query(10, ge=1, le=20, description="Maximum suggestions")
) -> Any:
    """
    Get search suggestions and autocomplete.
    
    Args:
        q: Partial search query
        limit: Maximum suggestions to return
        
    Returns:
        List of search suggestions
    """
    # TODO: Implement autocomplete with Elasticsearch
    
    sample_suggestions = [
        "temple tours kandy",
        "temple of tooth relic",
        "traditional cooking classes",
        "temples in colombo",
        "tea plantation tours",
        "sigiriya rock fortress",
        "ella hiking trails",
        "galle fort walking tour",
        "wildlife safari yala",
        "spice garden tours"
    ]
    
    # Filter suggestions based on query
    filtered_suggestions = [
        s for s in sample_suggestions 
        if q.lower() in s.lower()
    ]
    
    return {
        "query": q,
        "suggestions": filtered_suggestions[:limit]
    }


@router.get("/trending")
async def get_trending_searches(
    limit: int = Query(10, ge=1, le=20, description="Maximum trending searches")
) -> Any:
    """
    Get trending search queries.
    
    Args:
        limit: Maximum trending searches to return
        
    Returns:
        List of trending search queries
    """
    trending_searches = [
        {"query": "kandy temple tours", "trend_score": 95},
        {"query": "ella hiking", "trend_score": 88},
        {"query": "cooking classes colombo", "trend_score": 82},
        {"query": "sigiriya sunrise", "trend_score": 79},
        {"query": "galle fort tour", "trend_score": 76},
        {"query": "tea plantation visit", "trend_score": 74},
        {"query": "yala safari", "trend_score": 71},
        {"query": "whale watching mirissa", "trend_score": 68},
        {"query": "adams peak hike", "trend_score": 65},
        {"query": "colombo city tour", "trend_score": 62}
    ]
    
    return {
        "trending_searches": trending_searches[:limit],
        "updated_at": "2024-11-01T12:00:00Z"
    }


@router.get("/popular")
async def get_popular_activities(
    location: str = Query(None, description="Filter by location"),
    category: str = Query(None, description="Filter by category"),
    time_range: str = Query("week", description="Time range: day, week, month"),
    limit: int = Query(20, ge=1, le=50, description="Maximum activities")
) -> Any:
    """
    Get popular activities based on bookings and searches.
    
    Args:
        location: Optional location filter
        category: Optional category filter
        time_range: Time range for popularity calculation
        limit: Maximum activities to return
        
    Returns:
        List of popular activities with popularity scores
    """
    popular_activities = [
        {
            "id": 1,
            "title": "Temple of the Sacred Tooth Relic",
            "location": "Kandy",
            "category": "cultural",
            "popularity_score": 98,
            "bookings_count": 45,
            "search_count": 234
        },
        {
            "id": 2, 
            "title": "Sigiriya Rock Fortress",
            "location": "Sigiriya",
            "category": "historical",
            "popularity_score": 95,
            "bookings_count": 38,
            "search_count": 189
        },
        {
            "id": 3,
            "title": "Cooking Class with Local Family",
            "location": "Colombo",
            "category": "culinary", 
            "popularity_score": 91,
            "bookings_count": 32,
            "search_count": 156
        }
    ]
    
    return {
        "popular_activities": popular_activities[:limit],
        "filters": {
            "location": location,
            "category": category,
            "time_range": time_range
        },
        "updated_at": "2024-11-01T12:00:00Z"
    }