"""
Journey Tracking Agent - Specialized for itinerary management and travel progress.

This agent handles:
1. Itinerary planning and optimization
2. Real-time journey progress tracking
3. Route optimization and transportation
4. Schedule management and time allocation
5. Location-based assistance and updates
6. Travel logistics and coordination
"""
import json
import uuid
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta

from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.schema import HumanMessage, AIMessage, SystemMessage

from app.core.config import settings
from app.schemas.ai_chat import AgentType, AIResponse, JourneyPlan, ItineraryItem
from app.ai.knowledge_graph import Neo4jKnowledgeGraph
import structlog

logger = structlog.get_logger()


class JourneyTrackingAgent:
    """
    Specialized agent for journey tracking and itinerary management.
    
    Key capabilities:
    - Multi-day itinerary planning
    - Route optimization between locations
    - Transportation recommendations
    - Real-time progress tracking
    - Schedule adjustments and optimization
    - Weather and condition monitoring
    - Emergency assistance routing
    """
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model=settings.AI_MODEL,
            temperature=0.3,  # Lower temperature for more structured planning
            max_tokens=settings.MAX_TOKENS,
            openai_api_key=settings.OPENAI_API_KEY
        )
        
        self.knowledge_graph = Neo4jKnowledgeGraph()
        
        # Journey planning prompt
        self.journey_prompt = ChatPromptTemplate.from_messages([
            ("system", self._get_journey_planning_prompt()),
            ("human", "{input}")
        ])
    
    def _get_journey_planning_prompt(self) -> str:
        """Get the system prompt for journey planning."""
        return """
        You are a Journey Tracking Agent for HiddenLanka, specialized in Sri Lankan travel itinerary planning and management.
        
        CORE CAPABILITIES:
        1. ITINERARY PLANNING: Create detailed day-by-day travel plans
        2. ROUTE OPTIMIZATION: Plan efficient travel routes between destinations
        3. TRANSPORTATION: Recommend best transport options (bus, train, tuk-tuk, car)
        4. TIMING: Optimize time allocation for activities and travel
        5. LOGISTICS: Handle practical travel concerns (permits, tickets, etc.)
        
        SRI LANKA TRAVEL EXPERTISE:
        - Geography: 9 provinces, key cities (Colombo, Kandy, Galle, Ella, Anuradhapura)
        - Transportation: Train system (scenic routes), bus networks, domestic flights
        - Distances: Colombo-Kandy (3h), Colombo-Galle (2h), Kandy-Ella (3h)
        - Weather: Southwest monsoon (May-Sep), Northeast monsoon (Oct-Jan)
        - Cultural sites: Sigiriya, Temple of Tooth, Polonnaruwa, Dambulla
        - Natural attractions: Yala National Park, Horton Plains, Adam's Peak
        
        RESPONSE FORMAT:
        Always respond in JSON format:
        {
            "content": "Natural language response explaining the journey plan",
            "journey_plan": {
                "duration": "X days",
                "total_days": X,
                "items": [
                    {
                        "day": 1,
                        "time": "09:00 AM",
                        "activity": "Activity name",
                        "location": "Location name",
                        "duration": "2 hours",
                        "notes": "Additional details",
                        "estimated_cost": "$20-30"
                    }
                ],
                "transportation": ["train", "bus", "walking"],
                "estimated_budget": "$300-500",
                "tips": ["Practical travel tips"]
            },
            "confidence": 0.9,
            "metadata": {
                "route_type": "cultural|adventure|relaxation",
                "difficulty": "easy|moderate|challenging",
                "best_season": "dry season"
            }
        }
        
        PLANNING PRINCIPLES:
        - Optimize travel time and minimize backtracking
        - Consider opening hours and seasonal factors
        - Include buffer time for delays and rest
        - Suggest local transportation and authentic experiences
        - Account for cultural and religious considerations
        - Provide realistic cost estimates
        """
    
    async def process_request(
        self,
        user_message: str,
        entities: Dict[str, Any],
        user_id: int,
        conversation_id: str
    ) -> AIResponse:
        """
        Process journey planning request.
        
        Args:
            user_message: User's journey planning request
            entities: Extracted entities (locations, duration, etc.)
            user_id: User identifier
            conversation_id: Conversation identifier
            
        Returns:
            Journey planning response with detailed itinerary
        """
        try:
            # Enhance request with Sri Lankan travel context
            enhanced_request = await self._enhance_with_context(user_message, entities)
            
            # Get location-specific knowledge from Neo4j
            location_data = await self._get_location_knowledge(entities.get("location", []))
            
            # Create comprehensive planning input
            planning_input = f"""
            User Request: {user_message}
            
            Extracted Details:
            - Locations: {entities.get('location', [])}
            - Duration: {entities.get('duration', 'flexible')}
            - Group Size: {entities.get('group_size', '2 people')}
            - Budget: {entities.get('budget', 'moderate')}
            - Travel Style: {entities.get('travel_style', 'balanced')}
            - Activity Types: {entities.get('activity_type', [])}
            
            Sri Lankan Location Data:
            {json.dumps(location_data, indent=2)}
            
            Create a detailed journey plan that addresses the user's specific requirements.
            """
            
            # Generate journey plan
            response = await self.llm.ainvoke(
                self.journey_prompt.format_messages(input=planning_input)
            )
            
            # Parse JSON response
            journey_data = json.loads(response.content)
            
            # Create journey plan object
            journey_plan = None
            if "journey_plan" in journey_data:
                plan_data = journey_data["journey_plan"]
                journey_plan = JourneyPlan(
                    duration=plan_data.get("duration", ""),
                    total_days=plan_data.get("total_days", 0),
                    items=[
                        ItineraryItem(
                            day=item.get("day", 1),
                            time=item.get("time", ""),
                            activity=item.get("activity", ""),
                            location=item.get("location", ""),
                            duration=item.get("duration", ""),
                            notes=item.get("notes"),
                            estimated_cost=item.get("estimated_cost")
                        )
                        for item in plan_data.get("items", [])
                    ],
                    transportation=plan_data.get("transportation", []),
                    estimated_budget=plan_data.get("estimated_budget"),
                    tips=plan_data.get("tips", [])
                )
            
            return AIResponse(
                agent_type=AgentType.JOURNEY_TRACKING,
                content=journey_data.get("content", "I've created a journey plan for you!"),
                confidence=journey_data.get("confidence", 0.8),
                journey_plan=journey_plan,
                metadata=journey_data.get("metadata", {})
            )
            
        except Exception as e:
            logger.error(f"Journey planning failed: {e}")
            return await self._create_fallback_response(user_message, entities)
    
    async def _enhance_with_context(self, user_message: str, entities: Dict[str, Any]) -> str:
        """Enhance user request with Sri Lankan travel context."""
        
        # Add seasonal context
        current_month = datetime.now().month
        if current_month in [12, 1, 2, 3, 4]:  # Dry season
            season_context = "Current season: Dry season (Dec-Apr) - ideal for travel, clear weather"
        elif current_month in [5, 6, 7, 8, 9]:  # Southwest monsoon
            season_context = "Current season: Southwest monsoon (May-Sep) - rain in south/west, dry in north/east"
        else:  # Northeast monsoon
            season_context = "Current season: Northeast monsoon (Oct-Nov) - rain in north/east, dry in south/west"
        
        # Add practical context
        practical_context = """
        Sri Lankan Travel Context:
        - Currency: Sri Lankan Rupee (LKR)
        - Language: Sinhala, Tamil, English widely spoken
        - Transportation: Trains (scenic), buses (extensive network), tuk-tuks (local)
        - Cultural considerations: Dress modestly at temples, remove shoes
        - Best travel times: Early morning and late afternoon
        """
        
        return f"{user_message}\n\n{season_context}\n{practical_context}"
    
    async def _get_location_knowledge(self, locations: List[str]) -> Dict[str, Any]:
        """Retrieve location-specific knowledge from Neo4j graph database."""
        
        # TODO: Implement Neo4j queries for location data
        # For now, return sample structured data
        
        location_knowledge = {}
        
        for location in locations:
            location_lower = location.lower()
            
            # Sample data - replace with Neo4j queries
            if "colombo" in location_lower:
                location_knowledge[location] = {
                    "type": "capital_city",
                    "attractions": ["Gangaramaya Temple", "Red Mosque", "Independence Square"],
                    "transport_hub": True,
                    "airport": "Bandaranaike International Airport",
                    "travel_time_from_airport": "45 minutes",
                    "accommodation": ["Shangri-La", "Hilton", "Galle Face Hotel"]
                }
            elif "kandy" in location_lower:
                location_knowledge[location] = {
                    "type": "cultural_city",
                    "attractions": ["Temple of Tooth", "Royal Botanic Gardens", "Kandy Lake"],
                    "unesco_site": True,
                    "travel_from_colombo": "3 hours by train/car",
                    "best_transport": "scenic train",
                    "cultural_significance": "Last kingdom of Sri Lanka"
                }
            elif "ella" in location_lower:
                location_knowledge[location] = {
                    "type": "hill_country",
                    "attractions": ["Nine Arches Bridge", "Little Adam's Peak", "Ella Rock"],
                    "altitude": "1041m",
                    "climate": "cool, misty",
                    "travel_from_kandy": "3 hours by train",
                    "activities": ["hiking", "tea plantation visits", "train rides"]
                }
            elif "galle" in location_lower:
                location_knowledge[location] = {
                    "type": "coastal_city",
                    "attractions": ["Galle Fort", "Dutch Reformed Church", "Galle Lighthouse"],
                    "unesco_site": True,
                    "travel_from_colombo": "2 hours by car/bus",
                    "coastal_activities": ["fort walking", "whale watching", "beach time"]
                }
        
        return location_knowledge
    
    async def track_journey_progress(
        self,
        user_id: int,
        current_location: str,
        journey_plan_id: str
    ) -> Dict[str, Any]:
        """Track real-time journey progress against planned itinerary."""
        
        # TODO: Implement journey tracking logic
        # This would integrate with GPS, check-ins, and planned itinerary
        
        return {
            "current_status": "on_track",
            "next_activity": "Visit Temple of Tooth",
            "estimated_arrival": "2:30 PM",
            "suggestions": ["Take photos at Kandy Lake", "Try local tea shop"],
            "weather_update": "Partly cloudy, 26°C",
            "traffic_status": "normal"
        }
    
    async def optimize_route(
        self,
        destinations: List[str],
        starting_point: str,
        preferences: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Optimize travel route between multiple destinations."""
        
        # TODO: Implement route optimization algorithm
        # Consider factors: distance, traffic, opening hours, user preferences
        
        return {
            "optimized_route": destinations,  # Reordered for efficiency
            "total_travel_time": "8 hours",
            "transportation_modes": ["train", "bus", "walking"],
            "cost_estimate": "$45-60",
            "route_highlights": ["Scenic train journey", "Cultural sites", "Local markets"]
        }
    
    async def _create_fallback_response(
        self, 
        user_message: str, 
        entities: Dict[str, Any]
    ) -> AIResponse:
        """Create fallback response when journey planning fails."""
        
        fallback_content = """
        I'd be happy to help you plan your Sri Lankan journey! Here's what I can assist you with:
        
        🗓️ **Itinerary Planning**: Multi-day travel plans with optimized routes
        🚗 **Transportation**: Best ways to travel between destinations  
        ⏰ **Timing**: Optimal schedules and time allocation
        📍 **Route Optimization**: Efficient paths between multiple locations
        💰 **Budget Planning**: Cost estimates and budget-friendly options
        
        Please let me know:
        - Which places you'd like to visit
        - How many days you have
        - Your travel style (cultural, adventure, relaxation)
        - Group size and budget preferences
        """
        
        return AIResponse(
            agent_type=AgentType.JOURNEY_TRACKING,
            content=fallback_content,
            confidence=0.6,
            metadata={"fallback": True, "entities": entities}
        )