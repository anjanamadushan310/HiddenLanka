"""
Recommendation Agent - Specialized for activity and cultural recommendations.

This agent handles:
1. Personalized activity recommendations
2. Cultural experience suggestions
3. Hidden gems and authentic discoveries
4. User preference learning and adaptation
5. Seasonal and contextual recommendations
6. Local insights and cultural guidance
"""
import json
import uuid
from typing import Dict, List, Any, Optional
from datetime import datetime

from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.schema import HumanMessage, AIMessage, SystemMessage

from app.core.config import settings
from app.schemas.ai_chat import AgentType, AIResponse, ActivityRecommendation
from app.ai.knowledge_graph import Neo4jKnowledgeGraph
import structlog

logger = structlog.get_logger()


class RecommendationAgent:
    """
    Specialized agent for personalized activity and cultural recommendations.
    
    Key capabilities:
    - Contextual activity suggestions based on preferences
    - Cultural experience recommendations
    - Hidden gem discovery and local insights
    - Preference learning from user interactions
    - Seasonal and weather-based recommendations
    - Authentic Sri Lankan experience curation
    """
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model=settings.AI_MODEL,
            temperature=0.7,  # Higher temperature for creative recommendations
            max_tokens=settings.MAX_TOKENS,
            openai_api_key=settings.OPENAI_API_KEY
        )
        
        self.knowledge_graph = Neo4jKnowledgeGraph()
        
        # Recommendation prompt
        self.recommendation_prompt = ChatPromptTemplate.from_messages([
            ("system", self._get_recommendation_prompt()),
            ("human", "{input}")
        ])
    
    def _get_recommendation_prompt(self) -> str:
        """Get the system prompt for activity recommendations."""
        return """
        You are a Recommendation Agent for HiddenLanka, specialized in Sri Lankan cultural experiences and activities.
        
        EXPERTISE AREAS:
        1. CULTURAL EXPERIENCES: Temples, festivals, traditional arts, local customs
        2. ADVENTURE ACTIVITIES: Hiking, wildlife, water sports, extreme sports  
        3. CULINARY EXPERIENCES: Cooking classes, food tours, local markets
        4. HISTORICAL SITES: Ancient cities, colonial architecture, museums
        5. NATURAL ATTRACTIONS: National parks, beaches, mountains, waterfalls
        6. AUTHENTIC LOCAL: Village visits, craft workshops, community tourism
        
        SRI LANKAN CULTURAL KNOWLEDGE:
        - Religious Sites: Buddhist temples (Temple of Tooth, Dambulla), Hindu kovils, mosques, churches
        - Festivals: Vesak (May), Esala Perahera (July/Aug), Thai Pusam, Christmas
        - Arts & Crafts: Batik, wood carving, mask making, gem cutting, tea processing
        - Cuisine: Rice and curry, hoppers, kottu, string hoppers, local fruits
        - Wildlife: Elephants (Pinnawala), leopards (Yala), whales (Mirissa), birds
        - Tea Country: Nuwara Eliya, Ella, Haputale tea plantations
        
        RECOMMENDATION CATEGORIES:
        - Cultural Immersion: Authentic local experiences
        - Adventure & Nature: Outdoor activities and wildlife
        - Culinary Discoveries: Food and cooking experiences  
        - Historical Exploration: Ancient sites and heritage
        - Relaxation & Wellness: Spa, yoga, beach time
        - Photography & Arts: Scenic spots and creative workshops
        
        RESPONSE FORMAT:
        Always respond in JSON format:
        {
            "content": "Natural language response explaining recommendations",
            "recommendations": [
                {
                    "title": "Activity name",
                    "description": "Detailed description of the activity",
                    "location": "Specific location",
                    "price_range": "$10-25",
                    "duration": "2-3 hours",
                    "category": "cultural",
                    "rating": 4.8,
                    "confidence_score": 0.9,
                    "reasons": ["Matches interest in temples", "Highly rated by similar travelers"]
                }
            ],
            "confidence": 0.9,
            "metadata": {
                "recommendation_type": "cultural|adventure|culinary|historical",
                "personalization_factors": ["user preferences", "location", "season"],
                "hidden_gems": true
            }
        }
        
        RECOMMENDATION PRINCIPLES:
        - Prioritize authentic, local experiences over touristy attractions
        - Consider seasonal factors (weather, festivals, wildlife patterns)
        - Match activities to stated interests and travel style
        - Include mix of well-known and hidden gem recommendations
        - Provide practical details (cost, duration, booking requirements)
        - Explain WHY each recommendation fits the user's needs
        - Consider group size and accessibility requirements
        """
    
    async def process_request(
        self,
        user_message: str,
        entities: Dict[str, Any],
        user_id: int,
        conversation_id: str
    ) -> AIResponse:
        """
        Process recommendation request and generate personalized suggestions.
        
        Args:
            user_message: User's recommendation request
            entities: Extracted entities (interests, location, etc.)
            user_id: User identifier
            conversation_id: Conversation identifier
            
        Returns:
            Personalized activity recommendations
        """
        try:
            # Get user preferences and history
            user_profile = await self._get_user_preferences(user_id)
            
            # Enhance request with cultural context
            enhanced_request = await self._enhance_with_cultural_context(user_message, entities)
            
            # Get location-specific activities from knowledge graph
            activity_data = await self._get_activity_knowledge(
                entities.get("location", []),
                entities.get("activity_type", [])
            )
            
            # Create comprehensive recommendation input
            recommendation_input = f"""
            User Request: {user_message}
            
            User Profile:
            {json.dumps(user_profile, indent=2)}
            
            Extracted Preferences:
            - Locations: {entities.get('location', [])}
            - Activity Types: {entities.get('activity_type', [])}
            - Interests: {entities.get('interests', [])}
            - Travel Style: {entities.get('travel_style', 'balanced')}
            - Group Size: {entities.get('group_size', '2 people')}
            - Budget: {entities.get('budget', 'moderate')}
            
            Available Activities in Area:
            {json.dumps(activity_data, indent=2)}
            
            Generate personalized recommendations that match the user's interests and preferences.
            Focus on authentic Sri Lankan experiences and hidden gems.
            """
            
            # Generate recommendations
            response = await self.llm.ainvoke(
                self.recommendation_prompt.format_messages(input=recommendation_input)
            )
            
            # Parse JSON response
            recommendation_data = json.loads(response.content)
            
            # Create recommendation objects
            recommendations = []
            if "recommendations" in recommendation_data:
                for rec_data in recommendation_data["recommendations"]:
                    recommendation = ActivityRecommendation(
                        title=rec_data.get("title", ""),
                        description=rec_data.get("description", ""),
                        location=rec_data.get("location", ""),
                        price_range=rec_data.get("price_range"),
                        duration=rec_data.get("duration"),
                        category=rec_data.get("category", "general"),
                        rating=rec_data.get("rating"),
                        confidence_score=rec_data.get("confidence_score", 0.8),
                        reasons=rec_data.get("reasons", [])
                    )
                    recommendations.append(recommendation)
            
            return AIResponse(
                agent_type=AgentType.RECOMMENDATION,
                content=recommendation_data.get("content", "Here are some great recommendations for you!"),
                confidence=recommendation_data.get("confidence", 0.8),
                recommendations=recommendations,
                metadata=recommendation_data.get("metadata", {})
            )
            
        except Exception as e:
            logger.error(f"Recommendation generation failed: {e}")
            return await self._create_fallback_recommendations(user_message, entities)
    
    async def _get_user_preferences(self, user_id: int) -> Dict[str, Any]:
        """Retrieve user preferences and travel history."""
        
        # TODO: Implement database queries for user preferences
        # For now, return sample preferences
        
        return {
            "travel_style": "cultural",
            "interests": ["temples", "local food", "nature"],
            "previous_visits": ["Kandy", "Galle"],
            "activity_ratings": {
                "cultural": 4.8,
                "adventure": 3.2,
                "culinary": 4.5,
                "relaxation": 3.8
            },
            "budget_preference": "moderate",
            "group_type": "couple"
        }
    
    async def _enhance_with_cultural_context(self, user_message: str, entities: Dict[str, Any]) -> str:
        """Enhance request with Sri Lankan cultural context and seasonal information."""
        
        # Current date context
        current_date = datetime.now()
        current_month = current_date.month
        
        # Festival and seasonal context
        seasonal_context = ""
        if current_month in [5]:  # May - Vesak
            seasonal_context = "Vesak Festival season - Buddhist temple visits highly recommended"
        elif current_month in [7, 8]:  # July-August - Esala Perahera
            seasonal_context = "Esala Perahera season in Kandy - cultural pageants and ceremonies"
        elif current_month in [12, 1]:  # December-January - Peak season
            seasonal_context = "Peak tourist season - book popular activities in advance"
        elif current_month in [6, 7, 8, 9]:  # Monsoon season
            seasonal_context = "Monsoon season - indoor cultural activities and hill country visits recommended"
        
        # Cultural context
        cultural_context = """
        Sri Lankan Cultural Context:
        - Religious Etiquette: Dress modestly at temples, remove shoes and hats
        - Local Customs: Use right hand for giving/receiving, respect elders
        - Photography: Ask permission before photographing people, some temples restrict photos
        - Language: "Ayubowan" (hello), "Bohoma sthuthi" (thank you)
        - Tipping: 10% at restaurants, small tips for guides and drivers
        """
        
        return f"{user_message}\n\n{seasonal_context}\n{cultural_context}"
    
    async def _get_activity_knowledge(
        self, 
        locations: List[str], 
        activity_types: List[str]
    ) -> Dict[str, Any]:
        """Retrieve activity-specific knowledge from Neo4j graph database."""
        
        # TODO: Implement Neo4j queries for activity data
        # For now, return sample structured data
        
        activity_knowledge = {}
        
        # Sample activities by location
        location_activities = {
            "colombo": [
                {
                    "name": "Gangaramaya Temple Cultural Tour",
                    "type": "cultural",
                    "duration": "2 hours",
                    "cost": "$15-25",
                    "highlights": ["Buddhist architecture", "Cultural artifacts", "Lake views"]
                },
                {
                    "name": "Pettah Market Food Walk",
                    "type": "culinary",
                    "duration": "3 hours", 
                    "cost": "$30-40",
                    "highlights": ["Local street food", "Spice markets", "Cultural immersion"]
                }
            ],
            "kandy": [
                {
                    "name": "Temple of Tooth Sacred Experience",
                    "type": "cultural",
                    "duration": "1.5 hours",
                    "cost": "$10-15",
                    "highlights": ["Sacred Buddhist relic", "Daily ceremonies", "Royal heritage"]
                },
                {
                    "name": "Traditional Kandyan Dance Performance",
                    "type": "cultural",
                    "duration": "1 hour",
                    "cost": "$8-12",
                    "highlights": ["Classical dance", "Traditional music", "Colorful costumes"]
                }
            ],
            "ella": [
                {
                    "name": "Nine Arches Bridge Sunrise Hike",
                    "type": "adventure",
                    "duration": "3 hours",
                    "cost": "Free",
                    "highlights": ["Colonial railway", "Sunrise views", "Tea plantations"]
                },
                {
                    "name": "Traditional Tea Factory Visit",
                    "type": "cultural",
                    "duration": "2 hours",
                    "cost": "$20-30",
                    "highlights": ["Tea processing", "Tasting session", "Mountain views"]
                }
            ]
        }
        
        # Filter activities by requested locations and types
        for location in locations:
            location_lower = location.lower()
            if location_lower in location_activities:
                filtered_activities = location_activities[location_lower]
                if activity_types:
                    filtered_activities = [
                        act for act in filtered_activities
                        if any(act_type.lower() in act["type"].lower() for act_type in activity_types)
                    ]
                activity_knowledge[location] = filtered_activities
        
        return activity_knowledge
    
    async def learn_from_feedback(
        self,
        user_id: int,
        activity_id: str,
        rating: int,
        feedback: str
    ) -> None:
        """Learn from user feedback to improve future recommendations."""
        
        # TODO: Implement machine learning feedback loop
        # Store user ratings and feedback for recommendation model training
        
        logger.info(f"Learning from feedback: user={user_id}, activity={activity_id}, rating={rating}")
    
    async def get_seasonal_recommendations(
        self,
        location: str,
        month: int
    ) -> List[ActivityRecommendation]:
        """Get season-specific activity recommendations."""
        
        seasonal_activities = {
            # Dry season (Dec-Apr)
            "dry_season": [
                "Beach activities in Galle and Mirissa",
                "Wildlife safaris in Yala National Park", 
                "Hill country trekking",
                "Cultural site visits"
            ],
            # Southwest monsoon (May-Sep)
            "sw_monsoon": [
                "Hill country activities (Kandy, Ella)",
                "East coast beaches (Arugam Bay)",
                "Cultural indoor activities",
                "Tea plantation visits"
            ],
            # Northeast monsoon (Oct-Nov) 
            "ne_monsoon": [
                "South and west coast activities",
                "Cultural temple visits",
                "Cooking classes and indoor experiences",
                "Colombo city exploration"
            ]
        }
        
        # Determine season and return appropriate recommendations
        # This is a simplified version - would be enhanced with more detailed logic
        
        return []  # TODO: Implement seasonal recommendation logic
    
    async def _create_fallback_recommendations(
        self,
        user_message: str,
        entities: Dict[str, Any]
    ) -> AIResponse:
        """Create fallback recommendations when AI processing fails."""
        
        # Default Sri Lankan recommendations
        default_recommendations = [
            ActivityRecommendation(
                title="Temple of the Sacred Tooth Relic",
                description="Visit Sri Lanka's most sacred Buddhist temple in Kandy, housing a relic of Buddha's tooth. Experience daily ceremonies and explore the beautiful royal palace complex.",
                location="Kandy",
                price_range="$3-5",
                duration="1-2 hours",
                category="cultural",
                rating=4.8,
                confidence_score=0.9,
                reasons=["UNESCO World Heritage Site", "Most sacred Buddhist site", "Daily ceremonies"]
            ),
            ActivityRecommendation(
                title="Sri Lankan Cooking Class",
                description="Learn to cook authentic Sri Lankan dishes including rice and curry, hoppers, and traditional sweets with a local family.",
                location="Various locations",
                price_range="$25-40",
                duration="3-4 hours",
                category="culinary",
                rating=4.7,
                confidence_score=0.85,
                reasons=["Hands-on cultural experience", "Learn local recipes", "Family interaction"]
            ),
            ActivityRecommendation(
                title="Sigiriya Rock Fortress",
                description="Climb the ancient rock fortress of Sigiriya, marvel at the frescoes, and enjoy panoramic views from the summit of this UNESCO site.",
                location="Sigiriya",
                price_range="$30-40",
                duration="3-4 hours",
                category="historical",
                rating=4.6,
                confidence_score=0.9,
                reasons=["UNESCO World Heritage", "Ancient engineering marvel", "Spectacular views"]
            )
        ]
        
        fallback_content = f"""
        Here are some authentic Sri Lankan experiences I recommend:
        
        🏛️ **Cultural Immersion**: Visit sacred temples and experience local traditions
        🍛 **Culinary Adventures**: Learn to cook traditional dishes with local families
        🏰 **Historical Wonders**: Explore ancient cities and colonial heritage
        🌿 **Natural Beauty**: Discover tea plantations, national parks, and beaches
        
        Based on your interests in {', '.join(entities.get('interests', ['Sri Lankan culture']))}, 
        I can provide more specific recommendations for {', '.join(entities.get('location', ['your chosen destinations']))}.
        """
        
        return AIResponse(
            agent_type=AgentType.RECOMMENDATION,
            content=fallback_content,
            confidence=0.7,
            recommendations=default_recommendations,
            metadata={"fallback": True, "entities": entities}
        )