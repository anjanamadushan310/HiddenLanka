"""
Neo4j Knowledge Graph interface for Sri Lankan tourism domain knowledge.

This module provides access to the structured knowledge graph containing:
- Locations and their relationships
- Activities and experiences  
- Cultural information and context
- Seasonal and weather data
- Transportation networks
- User preferences and patterns
"""
import json
from typing import Dict, List, Any, Optional, Tuple
from neo4j import AsyncGraphDatabase
from app.core.config import settings
import structlog

logger = structlog.get_logger()


class Neo4jKnowledgeGraph:
    """
    Interface to Neo4j knowledge graph for Sri Lankan tourism domain.
    
    The knowledge graph contains nodes and relationships for:
    - Locations (cities, attractions, regions)
    - Activities (cultural, adventure, culinary, etc.)
    - Transportation routes and methods
    - Cultural context and customs
    - Seasonal patterns and recommendations
    - User preferences and behavior patterns
    """
    
    def __init__(self):
        self.driver = None
        self._connected = False
    
    async def connect(self):
        """Initialize connection to Neo4j database."""
        try:
            self.driver = AsyncGraphDatabase.driver(
                settings.NEO4J_URI,
                auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD)
            )
            self._connected = True
            logger.info("Connected to Neo4j knowledge graph")
        except Exception as e:
            logger.error(f"Failed to connect to Neo4j: {e}")
            self._connected = False
    
    async def close(self):
        """Close connection to Neo4j database."""
        if self.driver:
            await self.driver.close()
            self._connected = False
    
    async def get_location_info(self, location_name: str) -> Dict[str, Any]:
        """
        Get comprehensive information about a location.
        
        Args:
            location_name: Name of the location
            
        Returns:
            Location information including attractions, activities, and context
        """
        if not self._connected:
            await self.connect()
        
        try:
            async with self.driver.session() as session:
                # Cypher query to get location and related information
                query = """
                MATCH (l:Location {name: $location_name})
                OPTIONAL MATCH (l)-[:HAS_ATTRACTION]->(a:Attraction)
                OPTIONAL MATCH (l)-[:OFFERS_ACTIVITY]->(act:Activity)
                OPTIONAL MATCH (l)-[:CONNECTED_TO]->(transport:Transportation)
                OPTIONAL MATCH (l)-[:IN_REGION]->(r:Region)
                RETURN l, 
                       collect(DISTINCT a) as attractions,
                       collect(DISTINCT act) as activities,
                       collect(DISTINCT transport) as transportation,
                       r as region
                """
                
                result = await session.run(query, location_name=location_name)
                record = await result.single()
                
                if record:
                    return {
                        "location": dict(record["l"]),
                        "attractions": [dict(a) for a in record["attractions"] if a],
                        "activities": [dict(act) for act in record["activities"] if act],
                        "transportation": [dict(t) for t in record["transportation"] if t],
                        "region": dict(record["region"]) if record["region"] else None
                    }
                
                # If no data found in graph, return sample data
                return await self._get_sample_location_data(location_name)
                
        except Exception as e:
            logger.error(f"Failed to query location info: {e}")
            return await self._get_sample_location_data(location_name)
    
    async def get_activity_recommendations(
        self,
        user_preferences: Dict[str, Any],
        location: Optional[str] = None,
        activity_type: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Get activity recommendations based on user preferences.
        
        Args:
            user_preferences: User interests, travel style, etc.
            location: Optional location filter
            activity_type: Optional activity type filter
            
        Returns:
            List of recommended activities with relevance scores
        """
        if not self._connected:
            await self.connect()
        
        try:
            async with self.driver.session() as session:
                # Build dynamic query based on preferences
                query_parts = ["MATCH (a:Activity)"]
                params = {}
                
                if location:
                    query_parts.append("MATCH (l:Location {name: $location})-[:OFFERS_ACTIVITY]->(a)")
                    params["location"] = location
                
                if activity_type:
                    query_parts.append("WHERE a.type = $activity_type")
                    params["activity_type"] = activity_type
                
                # Add user preference matching
                interests = user_preferences.get("interests", [])
                if interests:
                    query_parts.append("AND ANY(interest IN $interests WHERE interest IN a.tags)")
                    params["interests"] = interests
                
                query_parts.extend([
                    "OPTIONAL MATCH (a)-[:LOCATED_IN]->(l:Location)",
                    "RETURN a, l",
                    "ORDER BY a.rating DESC",
                    "LIMIT 10"
                ])
                
                query = " ".join(query_parts)
                result = await session.run(query, **params)
                
                activities = []
                async for record in result:
                    activity = dict(record["a"])
                    location_info = dict(record["l"]) if record["l"] else {}
                    
                    activities.append({
                        "activity": activity,
                        "location": location_info,
                        "relevance_score": self._calculate_relevance_score(
                            activity, user_preferences
                        )
                    })
                
                return sorted(activities, key=lambda x: x["relevance_score"], reverse=True)
                
        except Exception as e:
            logger.error(f"Failed to get activity recommendations: {e}")
            return await self._get_sample_activities(location, activity_type)
    
    async def get_journey_route(
        self,
        start_location: str,
        end_location: str,
        preferences: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Get optimal route between locations with transportation options.
        
        Args:
            start_location: Starting point
            end_location: Destination
            preferences: Route preferences (fastest, scenic, budget, etc.)
            
        Returns:
            Route information with transportation options and waypoints
        """
        if not self._connected:
            await self.connect()
        
        try:
            async with self.driver.session() as session:
                # Find shortest path between locations
                query = """
                MATCH (start:Location {name: $start_location}),
                      (end:Location {name: $end_location})
                CALL gds.shortestPath.dijkstra.stream('location-graph', {
                    sourceNode: id(start),
                    targetNode: id(end),
                    relationshipWeightProperty: 'distance'
                })
                YIELD nodeId, cost
                RETURN gds.util.asNode(nodeId).name AS location, cost
                ORDER BY cost
                """
                
                params = {
                    "start_location": start_location,
                    "end_location": end_location
                }
                
                result = await session.run(query, **params)
                
                route_points = []
                total_cost = 0
                
                async for record in result:
                    route_points.append({
                        "location": record["location"],
                        "cumulative_distance": record["cost"]
                    })
                    total_cost = record["cost"]
                
                # Get transportation options
                transport_query = """
                MATCH (start:Location {name: $start_location})
                     -[t:TRANSPORT_TO]->
                     (end:Location {name: $end_location})
                RETURN t.method as method, 
                       t.duration as duration,
                       t.cost as cost,
                       t.frequency as frequency
                """
                
                transport_result = await session.run(transport_query, **params)
                transport_options = []
                
                async for record in transport_result:
                    transport_options.append({
                        "method": record["method"],
                        "duration": record["duration"],
                        "cost": record["cost"],
                        "frequency": record["frequency"]
                    })
                
                return {
                    "route": route_points,
                    "total_distance": total_cost,
                    "transportation": transport_options,
                    "estimated_duration": self._estimate_travel_time(total_cost, transport_options)
                }
                
        except Exception as e:
            logger.error(f"Failed to get journey route: {e}")
            return await self._get_sample_route(start_location, end_location)
    
    async def get_cultural_context(self, location: str) -> Dict[str, Any]:
        """
        Get cultural context and customs for a location.
        
        Args:
            location: Location name
            
        Returns:
            Cultural information, customs, and etiquette
        """
        if not self._connected:
            await self.connect()
        
        try:
            async with self.driver.session() as session:
                query = """
                MATCH (l:Location {name: $location})
                OPTIONAL MATCH (l)-[:HAS_CULTURE]->(c:Culture)
                OPTIONAL MATCH (l)-[:CELEBRATES]->(f:Festival)
                OPTIONAL MATCH (l)-[:SPEAKS]->(lang:Language)
                RETURN l, 
                       collect(DISTINCT c) as cultural_info,
                       collect(DISTINCT f) as festivals,
                       collect(DISTINCT lang) as languages
                """
                
                result = await session.run(query, location=location)
                record = await result.single()
                
                if record:
                    return {
                        "cultural_info": [dict(c) for c in record["cultural_info"] if c],
                        "festivals": [dict(f) for f in record["festivals"] if f],
                        "languages": [dict(lang) for lang in record["languages"] if lang],
                        "customs": await self._get_customs_for_location(location)
                    }
                
                return await self._get_sample_cultural_context(location)
                
        except Exception as e:
            logger.error(f"Failed to get cultural context: {e}")
            return await self._get_sample_cultural_context(location)
    
    def _calculate_relevance_score(
        self, 
        activity: Dict[str, Any], 
        user_preferences: Dict[str, Any]
    ) -> float:
        """Calculate relevance score for activity based on user preferences."""
        
        score = 0.0
        
        # Base rating
        base_rating = activity.get("rating", 3.0)
        score += (base_rating / 5.0) * 0.3  # 30% weight for base rating
        
        # Interest matching
        activity_tags = activity.get("tags", [])
        user_interests = user_preferences.get("interests", [])
        
        if user_interests and activity_tags:
            common_interests = set(activity_tags) & set(user_interests)
            interest_score = len(common_interests) / len(user_interests)
            score += interest_score * 0.4  # 40% weight for interest matching
        
        # Travel style matching
        user_style = user_preferences.get("travel_style", "")
        activity_style = activity.get("travel_style", "")
        if user_style and activity_style and user_style == activity_style:
            score += 0.2  # 20% weight for travel style match
        
        # Budget compatibility
        user_budget = user_preferences.get("budget", "moderate")
        activity_budget = activity.get("budget_level", "moderate")
        if user_budget == activity_budget:
            score += 0.1  # 10% weight for budget match
        
        return min(score, 1.0)  # Cap at 1.0
    
    def _estimate_travel_time(
        self, 
        distance: float, 
        transport_options: List[Dict[str, Any]]
    ) -> str:
        """Estimate travel time based on distance and transport options."""
        
        if transport_options:
            # Use the fastest available option
            min_duration = min(
                opt.get("duration", 999) 
                for opt in transport_options 
                if opt.get("duration")
            )
            return f"{min_duration} minutes"
        
        # Fallback estimation: assume 50 km/h average speed
        hours = distance / 50.0
        return f"{hours:.1f} hours"
    
    async def _get_customs_for_location(self, location: str) -> List[Dict[str, Any]]:
        """Get local customs and etiquette for a location."""
        
        # Sample customs data - in production, this would come from the graph
        customs = [
            {
                "category": "religious_sites",
                "description": "Remove shoes before entering temples",
                "importance": "high"
            },
            {
                "category": "dress_code", 
                "description": "Dress modestly when visiting religious sites",
                "importance": "high"
            },
            {
                "category": "greetings",
                "description": "Traditional greeting is 'Ayubowan' with palms together",
                "importance": "medium"
            }
        ]
        
        return customs
    
    # Sample data methods for when Neo4j is not available
    async def _get_sample_location_data(self, location_name: str) -> Dict[str, Any]:
        """Get sample location data when Neo4j is not available."""
        
        sample_data = {
            "colombo": {
                "location": {
                    "name": "Colombo",
                    "type": "city",
                    "region": "Western Province",
                    "population": 750000,
                    "description": "Commercial capital of Sri Lanka"
                },
                "attractions": [
                    {"name": "Gangaramaya Temple", "type": "temple", "rating": 4.5},
                    {"name": "Independence Square", "type": "monument", "rating": 4.0},
                    {"name": "Red Mosque", "type": "mosque", "rating": 4.2}
                ],
                "activities": [
                    {"name": "City Walking Tour", "type": "cultural", "duration": "3 hours"},
                    {"name": "Street Food Tour", "type": "culinary", "duration": "4 hours"}
                ],
                "transportation": [
                    {"type": "bus", "coverage": "extensive", "cost": "low"},
                    {"type": "tuk_tuk", "coverage": "local", "cost": "medium"},
                    {"type": "train", "coverage": "suburban", "cost": "low"}
                ]
            }
        }
        
        return sample_data.get(location_name.lower(), {
            "location": {"name": location_name, "type": "unknown"},
            "attractions": [],
            "activities": [],
            "transportation": []
        })
    
    async def _get_sample_activities(
        self, 
        location: Optional[str], 
        activity_type: Optional[str]
    ) -> List[Dict[str, Any]]:
        """Get sample activities when Neo4j is not available."""
        
        sample_activities = [
            {
                "activity": {
                    "name": "Temple of Tooth Visit",
                    "type": "cultural",
                    "rating": 4.8,
                    "tags": ["temple", "buddhist", "heritage"],
                    "duration": "2 hours",
                    "cost": "$5"
                },
                "location": {"name": "Kandy", "region": "Central Province"},
                "relevance_score": 0.9
            },
            {
                "activity": {
                    "name": "Cooking Class",
                    "type": "culinary", 
                    "rating": 4.6,
                    "tags": ["food", "local", "hands-on"],
                    "duration": "4 hours",
                    "cost": "$35"
                },
                "location": {"name": "Colombo", "region": "Western Province"},
                "relevance_score": 0.8
            }
        ]
        
        return sample_activities
    
    async def _get_sample_route(
        self, 
        start_location: str, 
        end_location: str
    ) -> Dict[str, Any]:
        """Get sample route when Neo4j is not available."""
        
        return {
            "route": [
                {"location": start_location, "cumulative_distance": 0},
                {"location": end_location, "cumulative_distance": 100}
            ],
            "total_distance": 100,
            "transportation": [
                {"method": "bus", "duration": "180", "cost": "$5", "frequency": "30min"},
                {"method": "train", "duration": "150", "cost": "$3", "frequency": "60min"}
            ],
            "estimated_duration": "2.5 hours"
        }
    
    async def _get_sample_cultural_context(self, location: str) -> Dict[str, Any]:
        """Get sample cultural context when Neo4j is not available."""
        
        return {
            "cultural_info": [
                {
                    "aspect": "religion",
                    "description": "Predominantly Buddhist with Hindu, Muslim, and Christian minorities",
                    "significance": "high"
                }
            ],
            "festivals": [
                {
                    "name": "Vesak",
                    "month": "May",
                    "type": "Buddhist",
                    "description": "Celebration of Buddha's birth, enlightenment, and death"
                }
            ],
            "languages": [
                {"name": "Sinhala", "speakers": "primary"},
                {"name": "Tamil", "speakers": "secondary"}, 
                {"name": "English", "speakers": "widely_understood"}
            ],
            "customs": await self._get_customs_for_location(location)
        }