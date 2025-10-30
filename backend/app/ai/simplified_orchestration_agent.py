"""
Simplified Orchestration Agent for HiddenLanka Tourism Platform.
This agent coordinates between 2 specialized agents (Tourism + Planning) to provide
intelligent, context-aware responses to user queries about Sri Lankan tourism.
"""

import asyncio
import logging
from datetime import datetime
from typing import Dict, Optional, Any, Tuple

from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.schema import HumanMessage, SystemMessage


class SimplifiedOrchestrationAgent:
    """
    Master orchestration agent that routes user queries to appropriate specialists.
    
    Routes to:
    - Tourism Agent: Attractions, culture, food, places
    - Planning Agent: Itineraries, bookings, schedules
    - Direct Response: Greetings, general chat
    """
    
    def __init__(self, openai_api_key: str, model: str = "gpt-3.5-turbo"):
        """Initialize the orchestration agent."""
        self.llm = ChatOpenAI(
            api_key=openai_api_key,
            model=model,
            temperature=0.3
        )
        
        # Intent classification system prompt
        self.classification_prompt = PromptTemplate(
            input_variables=["user_message"],
            template="""
You are an intelligent intent classifier for a Sri Lankan tourism platform.

Classify the user message into ONE of these categories:

TOURISM: Questions about Sri Lankan attractions, activities, places, culture, food, transportation
PLANNING: Trip planning, itineraries, bookings, schedules, recommendations, budget
GENERAL: Greetings, casual chat, unclear questions, off-topic conversations

Guidelines:
- TOURISM: "What is Sigiriya?", "Best beaches in Sri Lanka", "Local food recommendations"
- PLANNING: "Plan 5-day trip", "Create itinerary for Kandy", "Book activities in Galle"
- GENERAL: "Hello", "How are you?", "Weather today", unclear requests

User message: "{user_message}"

Respond with ONLY the category name: TOURISM, PLANNING, or GENERAL
"""
        )
        
        # General chat response template
        self.general_chat_prompt = PromptTemplate(
            input_variables=["user_message"],
            template="""
You are Serendib, a friendly AI assistant for Sri Lankan tourism. 

Respond warmly to this message and gently guide the conversation toward Sri Lankan tourism if appropriate.
Keep responses concise but helpful. Use emojis to make it engaging.

User: {user_message}

Response:"""
        )
        
        self.logger = logging.getLogger(__name__)
    
    async def classify_intent(self, message: str) -> Tuple[str, float]:
        """
        Classify user intent and return confidence score.
        
        Returns:
            Tuple[intent, confidence]: Intent category and confidence score (0.0-1.0)
        """
        try:
            # Create classification prompt
            messages = [
                SystemMessage(content="You are an expert intent classifier."),
                HumanMessage(content=self.classification_prompt.format(user_message=message))
            ]
            
            # Get classification
            response = await self.llm.ainvoke(messages)
            intent = response.content.strip().upper()
            
            # Validate and assign confidence
            valid_intents = {"TOURISM", "PLANNING", "GENERAL"}
            if intent in valid_intents:
                confidence = 0.9  # High confidence for valid classification
            else:
                intent = "GENERAL"  # Safe fallback
                confidence = 0.5   # Lower confidence for unclear
                
            self.logger.info(f"Intent classified: {intent} (confidence: {confidence:.2f})")
            return intent, confidence
            
        except Exception as e:
            self.logger.error(f"Intent classification error: {e}")
            return "GENERAL", 0.3  # Safe fallback with low confidence
    
    async def handle_general_chat(self, message: str) -> str:
        """Handle general conversation directly."""
        try:
            messages = [
                SystemMessage(content="You are Serendib, a friendly Sri Lankan tourism AI assistant."),
                HumanMessage(content=self.general_chat_prompt.format(user_message=message))
            ]
            
            response = await self.llm.ainvoke(messages)
            return response.content.strip()
            
        except Exception as e:
            self.logger.error(f"General chat error: {e}")
            return "Hello! 🌺 I'm Serendib, your Sri Lankan tourism assistant. I'd love to help you discover the beautiful island of Sri Lanka! What interests you most - our stunning beaches, ancient temples, or delicious cuisine? 🏝️"
    
    async def process_message(self, 
                            user_message: str,
                            tourism_agent,
                            planning_agent,
                            conversation_context: Optional[Dict] = None,
                            user_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Main orchestration logic: classify intent and route to appropriate agent.
        
        Args:
            user_message: User's input message
            tourism_agent: Tourism specialist agent
            planning_agent: Trip planning specialist agent
            conversation_context: Previous conversation context
            user_id: User identifier for personalization
            
        Returns:
            Dict containing response, agent_used, intent, and confidence
        """
        
        try:
            self.logger.info(f"Processing message: {user_message[:50]}...")
            
            # Step 1: Classify intent
            intent, confidence = await self.classify_intent(user_message)
            
            # Step 2: Route to appropriate agent based on intent and confidence
            if intent == "TOURISM" and confidence > 0.7:
                response = await tourism_agent.process_message(
                    message=user_message,
                    context=conversation_context
                )
                agent_used = "Tourism Expert 🏝️"
                
            elif intent == "PLANNING" and confidence > 0.7:
                response = await planning_agent.process_message(
                    message=user_message,
                    context=conversation_context
                )
                agent_used = "Planning Assistant 📋"
                
            else:
                # Handle general conversation or low confidence cases
                response = await self.handle_general_chat(user_message)
                agent_used = "Serendib (General Assistant) 💬"
            
            # Step 3: Return unified response with metadata
            result = {
                "response": response,
                "agent_used": agent_used,
                "intent": intent,
                "confidence": confidence,
                "timestamp": datetime.utcnow().isoformat(),
                "processing_time": "< 3s"  # You could measure actual time
            }
            
            self.logger.info(f"Response generated by {agent_used} (confidence: {confidence:.2f})")
            return result
            
        except Exception as e:
            self.logger.error(f"Orchestration error: {e}")
            
            # Graceful fallback response
            return {
                "response": "I apologize, but I'm experiencing some technical difficulties. 🔧 Please try rephrasing your question, and I'll do my best to help you explore beautiful Sri Lanka! 🇱🇰",
                "agent_used": "Error Handler",
                "intent": "ERROR",
                "confidence": 0.0,
                "timestamp": datetime.utcnow().isoformat(),
                "error": str(e)
            }
    
    async def get_agent_capabilities(self) -> Dict[str, List[str]]:
        """Return capabilities of each agent for frontend display."""
        return {
            "Tourism Expert 🏝️": [
                "Attraction information and history",
                "Cultural sites and temples",
                "Local cuisine recommendations", 
                "Transportation options",
                "Cultural etiquette tips"
            ],
            "Planning Assistant 📋": [
                "Custom itinerary creation",
                "Budget planning and estimates",
                "Accommodation suggestions",
                "Activity booking assistance",
                "Timeline optimization"
            ],
            "Serendib (General) 💬": [
                "Friendly conversation",
                "Basic travel questions",
                "Platform guidance",
                "Tourism topic suggestions"
            ]
        }
    
    async def analyze_conversation_flow(self, 
                                     conversation_history: List[Dict]) -> Dict[str, Any]:
        """Analyze conversation patterns for optimization."""
        if not conversation_history:
            return {"status": "no_history"}
        
        # Count agent usage
        agent_usage = {}
        intents = []
        
        for message in conversation_history:
            agent = message.get("agent_used", "Unknown")
            intent = message.get("intent", "Unknown")
            
            agent_usage[agent] = agent_usage.get(agent, 0) + 1
            intents.append(intent)
        
        return {
            "total_messages": len(conversation_history),
            "agent_distribution": agent_usage,
            "dominant_intent": max(set(intents), key=intents.count) if intents else None,
            "conversation_flow": "analyzed"
        }


# Singleton instance for easy import
orchestration_agent = None

def get_orchestration_agent(openai_api_key: str) -> SimplifiedOrchestrationAgent:
    """Get or create orchestration agent singleton."""
    global orchestration_agent
    if orchestration_agent is None:
        orchestration_agent = SimplifiedOrchestrationAgent(openai_api_key)
    return orchestration_agent