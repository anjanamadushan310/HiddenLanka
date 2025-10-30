"""
Tourism Expert Agent - Specialized in Sri Lankan tourism information.

This agent handles:
- Tourist attractions and historical sites
- Cultural information and customs
- Local cuisine and dining recommendations
- Transportation and logistics
- Regional information and travel tips
"""

import logging
from datetime import datetime
from typing import Dict, Optional, List

from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.schema import HumanMessage, SystemMessage


class TourismExpertAgent:
    """
    Expert agent specializing in Sri Lankan tourism knowledge.
    Provides detailed information about attractions, culture, food, and logistics.
    """
    
    def __init__(self, openai_api_key: str, model: str = "gpt-3.5-turbo"):
        """Initialize the Tourism Expert Agent."""
        self.llm = ChatOpenAI(
            api_key=openai_api_key,
            model=model,
            temperature=0.7  # Slightly higher for more engaging responses
        )
        
        # Main tourism expert prompt
        self.expert_prompt = PromptTemplate(
            input_variables=["user_message", "context", "knowledge"],
            template="""
You are Ranil, an experienced Sri Lankan tourism expert with 20+ years of local knowledge. You're passionate about sharing the beauty and culture of Sri Lanka.

Your expertise includes:
🏛️ HISTORICAL SITES: Sigiriya, Polonnaruwa, Anuradhapura, Dambulla, Galle Fort
🏝️ NATURAL ATTRACTIONS: Beaches (Mirissa, Unawatuna, Arugam Bay), National Parks (Yala, Udawalawe), Mountains (Adam's Peak, Ella)
🏛️ CULTURAL SITES: Temple of the Tooth (Kandy), various Buddhist temples, local festivals
🍛 CUISINE: Rice & curry, hoppers, kottu, local fruits, tea culture
🚗 TRANSPORTATION: Tuk-tuks, trains, buses, domestic flights
💡 LOCAL TIPS: Best times to visit, cultural etiquette, dress codes, local customs

Context from conversation: {context}
Additional knowledge: {knowledge}

User Question: "{user_message}"

Provide a warm, informative response that includes:
1. Direct answer to their question
2. Specific recommendations with names/locations
3. Practical tips (timing, costs, how to get there)  
4. Cultural insights or interesting facts
5. Related suggestions they might enjoy

Use emojis to make it engaging and include approximate costs in USD when relevant.
Keep responses detailed but conversational, as if chatting with a friend.

Response:"""
        )
        
        self.logger = logging.getLogger(__name__)
        
        # Knowledge base for quick reference
        self.knowledge_base = {
            "attractions": {
                "sigiriya": "Ancient rock fortress, UNESCO site, $30 entrance, best visited early morning",
                "kandy": "Cultural capital, Temple of the Tooth, traditional dance shows",
                "galle": "Dutch colonial fort, UNESCO site, great for walking and shopping",
                "ella": "Hill country town, Nine Arch Bridge, Little Adam's Peak hiking"
            },
            "beaches": {
                "mirissa": "Whale watching (Nov-Apr), beautiful sunsets, relaxed vibe",
                "unawatuna": "Family-friendly, calm waters, good restaurants",
                "arugam_bay": "Surfing paradise (May-Sep), backpacker friendly"
            },
            "food": {
                "rice_curry": "Traditional meal, various curries with rice, $2-5",
                "hoppers": "Bowl-shaped pancakes, egg hoppers popular, $0.50-1",
                "kottu": "Stir-fried roti with vegetables/meat, street food favorite, $2-4"
            }
        }
    
    async def process_message(self, message: str, context: Optional[Dict] = None) -> str:
        """
        Process tourism-related questions and provide expert advice.
        
        Args:
            message: User's tourism question
            context: Previous conversation context
            
        Returns:
            Detailed tourism response with recommendations
        """
        try:
            self.logger.info(f"Tourism agent processing: {message[:50]}...")
            
            # Extract relevant knowledge
            knowledge = self._get_relevant_knowledge(message)
            
            # Format context
            context_str = self._format_context(context)
            
            # Create response
            messages = [
                SystemMessage(content="You are Ranil, a passionate Sri Lankan tourism expert."),
                HumanMessage(content=self.expert_prompt.format(
                    user_message=message,
                    context=context_str,
                    knowledge=knowledge
                ))
            ]
            
            response = await self.llm.ainvoke(messages)
            result = response.content.strip()
            
            # Add contextual tips based on message content
            result = self._add_contextual_tips(result, message)
            
            self.logger.info("Tourism response generated successfully")
            return result
            
        except Exception as e:
            self.logger.error(f"Tourism agent error: {e}")
            return self._get_fallback_response(message)
    
    def _get_relevant_knowledge(self, message: str) -> str:
        """Extract relevant knowledge from the knowledge base."""
        message_lower = message.lower()
        relevant_info = []
        
        # Check for attractions
        for attraction, info in self.knowledge_base["attractions"].items():
            if attraction in message_lower or any(word in message_lower for word in attraction.split('_')):
                relevant_info.append(f"{attraction.title()}: {info}")
        
        # Check for beaches
        for beach, info in self.knowledge_base["beaches"].items():
            if beach in message_lower or any(word in message_lower for word in beach.split('_')):
                relevant_info.append(f"{beach.title()}: {info}")
        
        # Check for food
        for food, info in self.knowledge_base["food"].items():
            if food in message_lower or any(word in message_lower for word in food.split('_')):
                relevant_info.append(f"{food.replace('_', ' ').title()}: {info}")
        
        return " | ".join(relevant_info) if relevant_info else "General Sri Lankan tourism knowledge"
    
    def _format_context(self, context: Optional[Dict]) -> str:
        """Format conversation context for better responses."""
        if not context:
            return "First-time visitor asking about Sri Lanka"
        
        context_parts = []
        if context.get("previous_topics"):
            context_parts.append(f"Previously discussed: {', '.join(context['previous_topics'])}")
        if context.get("interests"):
            context_parts.append(f"Interested in: {', '.join(context['interests'])}")
        if context.get("budget"):
            context_parts.append(f"Budget level: {context['budget']}")
        
        return " | ".join(context_parts) if context_parts else "General inquiry"
    
    def _add_contextual_tips(self, response: str, message: str) -> str:
        """Add relevant tips based on message content."""
        message_lower = message.lower()
        additional_tips = []
        
        # Add specific tips based on keywords
        if "temple" in message_lower:
            additional_tips.append("\n\n🙏 Temple Etiquette: Dress modestly (cover shoulders & knees), remove shoes, no pointing feet toward Buddha statues")
        
        if "beach" in message_lower:
            additional_tips.append("\n\n🏖️ Beach Tips: Best time is early morning or evening. Avoid midday sun (11am-3pm)")
        
        if "food" in message_lower or "restaurant" in message_lower:
            additional_tips.append("\n\n🍛 Food Tips: Try local 'rice and curry' for authentic experience. Most places accept USD, but LKR gets better prices")
        
        if "transport" in message_lower or "travel" in message_lower:
            additional_tips.append("\n\n🚗 Transport Tips: Tuk-tuks for short distances, trains for scenic routes, private cars for comfort")
        
        if any(word in message_lower for word in ["cost", "price", "budget", "expensive"]):
            additional_tips.append("\n\n💰 Budget Guide: Budget travelers: $20-30/day | Mid-range: $40-60/day | Luxury: $80+/day")
        
        return response + "".join(additional_tips)
    
    def _get_fallback_response(self, message: str) -> str:
        """Provide a helpful fallback response when there's an error."""
        return """
🏝️ I'd love to help you discover Sri Lanka's amazing attractions! 

Here are some highlights to get you started:

🏛️ **Must-Visit Sites:**
- Sigiriya Rock Fortress (ancient marvel)
- Temple of the Tooth, Kandy (sacred site)
- Galle Fort (colonial architecture)

🏖️ **Beautiful Beaches:**
- Mirissa (whale watching)
- Unawatuna (family-friendly)
- Arugam Bay (surfing)

🍛 **Local Cuisine:**
- Rice & curry (traditional meal)
- Hoppers (delicious pancakes)
- Fresh tropical fruits

Could you tell me more specifically what interests you? I'm here to help plan your perfect Sri Lankan adventure! 🌺
"""

    def get_specializations(self) -> List[str]:
        """Return list of tourism specializations."""
        return [
            "Historical sites and UNESCO World Heritage locations",
            "Beach destinations and water activities", 
            "Cultural attractions and religious sites",
            "Local cuisine and dining experiences",
            "Transportation and logistics",
            "Regional information and travel routes",
            "Cultural etiquette and local customs",
            "Budget planning and cost estimates",
            "Seasonal recommendations and timing"
        ]


# Convenience function for external usage
def create_tourism_agent(openai_api_key: str) -> TourismExpertAgent:
    """Create and return a tourism expert agent instance."""
    return TourismExpertAgent(openai_api_key)