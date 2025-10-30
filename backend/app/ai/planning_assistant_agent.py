"""
Planning Assistant Agent - Specialized in Sri Lankan trip planning and itinerary creation.

This agent handles:
- Custom itinerary creation and optimization
- Budget planning and cost estimates
- Accommodation recommendations
- Activity booking assistance
- Timeline and schedule management
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, Optional, List, Tuple

from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.schema import HumanMessage, SystemMessage


class PlanningAssistantAgent:
    """
    Expert agent specializing in Sri Lankan trip planning and itinerary creation.
    Creates practical, detailed itineraries with timing, costs, and logistics.
    """
    
    def __init__(self, openai_api_key: str, model: str = "gpt-3.5-turbo"):
        """Initialize the Planning Assistant Agent."""
        self.llm = ChatOpenAI(
            api_key=openai_api_key,
            model=model,
            temperature=0.6  # Balanced creativity for practical planning
        )
        
        # Main planning prompt
        self.planning_prompt = PromptTemplate(
            input_variables=["user_message", "duration", "interests", "budget", "context"],
            template="""
You are Priya, an expert Sri Lankan trip planner with 15+ years of experience creating memorable itineraries. You excel at practical, detailed planning that maximizes experiences while managing time and budget efficiently.

Your planning expertise includes:
📅 ITINERARY CREATION: Day-by-day schedules with optimal timing
💰 BUDGET PLANNING: Accurate cost estimates for all budget levels
🏨 ACCOMMODATIONS: Hotels, guesthouses, eco-lodges recommendations  
🚗 TRANSPORTATION: Most efficient routes and transport modes
⏰ TIMING OPTIMIZATION: Best times to visit attractions, seasonal considerations
🎯 ACTIVITY COORDINATION: Booking assistance and logistics

Trip Details Extracted:
Duration: {duration}
Interests: {interests} 
Budget Level: {budget}
Context: {context}

User Request: "{user_message}"

Create a detailed response that includes:

1. **ITINERARY OVERVIEW** (if multi-day trip)
   - Day-by-day breakdown with morning/afternoon/evening activities
   - Travel times between locations
   - Rest periods and meal suggestions

2. **PRACTICAL DETAILS**
   - Estimated costs (accommodation, transport, activities, meals)
   - Best times to visit each attraction
   - Transportation options with approximate costs
   - Booking requirements and advance notice needed

3. **INSIDER TIPS**
   - Money-saving strategies
   - Local insights for better experiences
   - What to pack for specific activities
   - Cultural considerations for planned activities

4. **NEXT STEPS**
   - What to book first
   - Flexible vs fixed elements
   - Alternative options if plans change

Use emojis for visual appeal and provide specific costs in USD. Keep it practical and actionable!

Response:"""
        )
        
        self.logger = logging.getLogger(__name__)
        
        # Planning knowledge base
        self.planning_data = {
            "duration_templates": {
                "1_day": ["Choose 1-2 main attractions", "Include travel time", "Plan meals nearby"],
                "3_days": ["Mix culture & nature", "Base in 1-2 locations", "Allow rest time"],
                "1_week": ["Cover 3-4 regions", "Mix activities", "Include down time"],
                "2_weeks": ["Comprehensive tour", "All major regions", "Varied experiences"]
            },
            "budget_ranges": {
                "budget": {"accommodation": 15-25, "meals": 10-15, "transport": 10-20, "activities": 5-15},
                "mid-range": {"accommodation": 30-60, "meals": 15-25, "transport": 20-40, "activities": 15-30},
                "luxury": {"accommodation": 80-200, "meals": 25-50, "transport": 40-100, "activities": 30-75}
            },
            "regional_circuits": {
                "cultural_triangle": ["Anuradhapura", "Polonnaruwa", "Sigiriya", "Dambulla"],
                "hill_country": ["Kandy", "Nuwara Eliya", "Ella", "Haputale"],
                "south_coast": ["Galle", "Mirissa", "Weligama", "Tangalle"],
                "east_coast": ["Trincomalee", "Arugam Bay", "Batticaloa"]
            }
        }
    
    async def process_message(self, message: str, context: Optional[Dict] = None) -> str:
        """
        Process trip planning requests and create detailed itineraries.
        
        Args:
            message: User's planning request
            context: Previous conversation context
            
        Returns:
            Detailed planning response with itinerary and practical information
        """
        try:
            self.logger.info(f"Planning agent processing: {message[:50]}...")
            
            # Extract planning parameters
            duration = self._extract_duration(message)
            interests = self._extract_interests(message)
            budget = self._extract_budget(message, context)
            
            # Format context
            context_str = self._format_context(context)
            
            # Create planning response
            messages = [
                SystemMessage(content="You are Priya, an expert Sri Lankan trip planner."),
                HumanMessage(content=self.planning_prompt.format(
                    user_message=message,
                    duration=duration,
                    interests=interests,
                    budget=budget,
                    context=context_str
                ))
            ]
            
            response = await self.llm.ainvoke(messages)
            result = response.content.strip()
            
            # Add planning-specific enhancements
            result = self._add_planning_enhancements(result, duration, interests, budget)
            
            self.logger.info("Planning response generated successfully")
            return result
            
        except Exception as e:
            self.logger.error(f"Planning agent error: {e}")
            return self._get_fallback_planning_response(message)
    
    def _extract_duration(self, message: str) -> str:
        """Extract trip duration from user message."""
        message_lower = message.lower()
        
        # Look for specific duration indicators
        if any(phrase in message_lower for phrase in ["1 day", "one day", "single day"]):
            return "1 day"
        elif any(phrase in message_lower for phrase in ["2 day", "two day", "weekend"]):
            return "2 days"
        elif any(phrase in message_lower for phrase in ["3 day", "three day"]):
            return "3 days"
        elif any(phrase in message_lower for phrase in ["week", "7 day", "seven day"]):
            return "1 week"
        elif any(phrase in message_lower for phrase in ["2 week", "two week", "fortnight"]):
            return "2 weeks"
        elif "month" in message_lower:
            return "1 month"
        else:
            return "Please specify duration"
    
    def _extract_interests(self, message: str) -> str:
        """Extract user interests from message content."""
        message_lower = message.lower()
        interests = []
        
        # Cultural interests
        if any(word in message_lower for word in ["culture", "temple", "history", "heritage", "traditional"]):
            interests.append("Cultural sites & heritage")
        
        # Nature interests  
        if any(word in message_lower for word in ["nature", "wildlife", "safari", "national park", "animals"]):
            interests.append("Nature & wildlife")
        
        # Beach interests
        if any(word in message_lower for word in ["beach", "ocean", "swim", "surf", "diving", "snorkel"]):
            interests.append("Beaches & water activities")
        
        # Adventure interests
        if any(word in message_lower for word in ["hiking", "trekking", "climb", "adventure", "mountain"]):
            interests.append("Adventure & hiking")
        
        # Food interests
        if any(word in message_lower for word in ["food", "cuisine", "cooking", "restaurant", "local food"]):
            interests.append("Local cuisine & food experiences")
        
        # Relaxation interests
        if any(word in message_lower for word in ["relax", "spa", "peaceful", "quiet", "wellness"]):
            interests.append("Relaxation & wellness")
        
        return ", ".join(interests) if interests else "General exploration & sightseeing"
    
    def _extract_budget(self, message: str, context: Optional[Dict] = None) -> str:
        """Determine budget level from message and context."""
        message_lower = message.lower()
        
        # Check for explicit budget mentions
        if any(word in message_lower for word in ["budget", "cheap", "backpack", "economical"]):
            return "Budget ($20-40/day)"
        elif any(word in message_lower for word in ["luxury", "premium", "high-end", "expensive"]):
            return "Luxury ($80+/day)"
        elif any(word in message_lower for word in ["mid-range", "moderate", "comfortable"]):
            return "Mid-range ($40-80/day)"
        
        # Check context for previous budget discussions
        if context and context.get("budget_preference"):
            return context["budget_preference"]
        
        return "Mid-range ($40-80/day)"  # Default assumption
    
    def _format_context(self, context: Optional[Dict]) -> str:
        """Format conversation context for planning."""
        if not context:
            return "First-time planning request"
        
        context_parts = []
        if context.get("group_size"):
            context_parts.append(f"Group size: {context['group_size']}")
        if context.get("travel_style"):
            context_parts.append(f"Travel style: {context['travel_style']}")
        if context.get("previous_destinations"):
            context_parts.append(f"Previously discussed: {', '.join(context['previous_destinations'])}")
        
        return " | ".join(context_parts) if context_parts else "General planning inquiry"
    
    def _add_planning_enhancements(self, response: str, duration: str, interests: str, budget: str) -> str:
        """Add planning-specific tips and enhancements."""
        enhancements = []
        
        # Duration-specific tips
        if "1 day" in duration:
            enhancements.append("\n\n⏰ **One-Day Planning Tip**: Start early (7-8 AM) and focus on one main region to avoid rushing!")
        elif "week" in duration:
            enhancements.append("\n\n📅 **Weekly Trip Tip**: Book accommodations in advance, especially during peak season (Dec-Mar)")
        
        # Interest-specific tips
        if "cultural" in interests.lower():
            enhancements.append("\n\n🏛️ **Cultural Tip**: Many temples close during lunch (12-2 PM). Plan accordingly!")
        
        if "beach" in interests.lower():
            enhancements.append("\n\n🏖️ **Beach Tip**: West/South coasts best Nov-Apr, East coast best May-Sep")
        
        # Budget-specific tips
        if "budget" in budget.lower():
            enhancements.append("\n\n💰 **Budget Hack**: Use public buses and trains - they're incredibly cheap and a cultural experience!")
        elif "luxury" in budget.lower():
            enhancements.append("\n\n✨ **Luxury Tip**: Book heritage hotels in advance - places like Galle Face Hotel fill up quickly!")
        
        # General planning reminder
        enhancements.append("\n\n📋 **Planning Reminder**: Weather can change plans - have backup indoor activities ready!")
        
        return response + "".join(enhancements)
    
    def _get_fallback_planning_response(self, message: str) -> str:
        """Provide helpful fallback response for planning errors."""
        return """
📋 I'd love to help plan your perfect Sri Lankan adventure! 

To create the best itinerary for you, please share:

⏰ **Duration**: How many days will you be visiting?
🎯 **Interests**: What excites you most?
   - 🏛️ Culture & history (temples, ancient sites)
   - 🏖️ Beaches & water activities  
   - 🌿 Nature & wildlife (safaris, hiking)
   - 🍛 Food experiences & cooking classes

💰 **Budget Level**: 
   - Budget: $20-40/day
   - Mid-range: $40-80/day  
   - Luxury: $80+/day

👥 **Group**: Solo, couple, family, or group?

Once I know these details, I can create a detailed day-by-day itinerary with:
✅ Optimal timing and routes
✅ Accommodation recommendations
✅ Transportation options
✅ Cost estimates
✅ Booking priorities

What would you like to explore first? 🌺
"""
    
    def get_planning_specializations(self) -> List[str]:
        """Return list of planning specializations."""
        return [
            "Custom itinerary creation (1 day to 1 month)",
            "Budget planning and cost optimization",
            "Accommodation recommendations (all levels)",
            "Transportation planning and route optimization", 
            "Activity coordination and booking assistance",
            "Seasonal planning and weather considerations",
            "Group travel logistics",
            "Solo traveler safety and recommendations",
            "Family-friendly activity selection",
            "Honeymoon and romantic trip planning"
        ]
    
    def get_sample_itineraries(self) -> Dict[str, Dict]:
        """Return sample itinerary templates."""
        return {
            "3_day_cultural": {
                "title": "3-Day Cultural Triangle",
                "destinations": ["Sigiriya", "Polonnaruwa", "Dambulla"],
                "budget_estimate": "$120-200 total",
                "highlights": ["Ancient rock fortress", "Medieval ruins", "Cave temples"]
            },
            "1_week_highlights": {
                "title": "1-Week Sri Lanka Highlights", 
                "destinations": ["Colombo", "Kandy", "Ella", "Yala", "Galle"],
                "budget_estimate": "$280-560 total",
                "highlights": ["Cultural capital", "Hill country", "Safari", "Colonial fort"]
            },
            "5_day_beach_culture": {
                "title": "5-Day Beach & Culture Mix",
                "destinations": ["Kandy", "Ella", "Mirissa", "Galle"],
                "budget_estimate": "$200-400 total", 
                "highlights": ["Temple of Tooth", "Nine Arch Bridge", "Whale watching", "Fort walk"]
            }
        }


# Convenience function for external usage
def create_planning_agent(openai_api_key: str) -> PlanningAssistantAgent:
    """Create and return a planning assistant agent instance."""
    return PlanningAssistantAgent(openai_api_key)