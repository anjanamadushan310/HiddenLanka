"""
Simplified AI Chat Service - Orchestrates the 2-agent system and manages conversations.
"""
import uuid
import json
from typing import Dict, List, Any, Optional
from datetime import datetime

from app.ai.simplified_orchestration_agent import SimplifiedOrchestrationAgent
from app.ai.tourism_expert_agent import TourismExpertAgent
from app.ai.planning_assistant_agent import PlanningAssistantAgent
from app.schemas.ai_chat import ChatResponse, ConversationHistory, ChatMessage
from app.core.config import get_settings
import structlog

logger = structlog.get_logger()


class SimplifiedAIChatService:
    """
    Simplified service for managing AI chat with 2 specialized agents.
    
    Architecture:
    - 1 Orchestration Agent (routes requests)
    - 1 Tourism Expert Agent (attractions, culture, food)
    - 1 Planning Assistant Agent (itineraries, bookings)
    """
    
    def __init__(self):
        self.settings = get_settings()
        
        # Initialize the 2-agent system
        self.orchestration_agent = SimplifiedOrchestrationAgent(
            openai_api_key=self.settings.openai_api_key
        )
        self.tourism_agent = TourismExpertAgent(
            openai_api_key=self.settings.openai_api_key
        )
        self.planning_agent = PlanningAssistantAgent(
            openai_api_key=self.settings.openai_api_key
        )
        
        logger.info("Simplified AI Chat Service initialized with 2-agent system")
    
    async def process_message(self, 
                            message: str,
                            user_id: str,
                            conversation_id: Optional[str] = None,
                            context: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Process user message through the 2-agent system.
        
        Args:
            message: User's input message
            user_id: User identifier
            conversation_id: Optional conversation ID
            context: Optional context from frontend
            
        Returns:
            Dict with response, conversation_id, agent_used, etc.
        """
        try:
            logger.info(f"Processing message for user {user_id}: {message[:50]}...")
            
            # Get conversation context if available
            conversation_context = await self._get_conversation_context(
                conversation_id, user_id
            ) if conversation_id else None
            
            # Process through orchestration agent
            ai_response = await self.orchestration_agent.process_message(
                user_message=message,
                tourism_agent=self.tourism_agent,
                planning_agent=self.planning_agent,
                conversation_context=conversation_context,
                user_id=user_id
            )
            
            # Generate conversation ID if not provided
            if not conversation_id:
                conversation_id = str(uuid.uuid4())
            
            # Save conversation (you can implement MongoDB/database storage here)
            await self._save_conversation(
                user_id=user_id,
                conversation_id=conversation_id,
                user_message=message,
                ai_response=ai_response,
                context=context
            )
            
            # Return structured response
            return {
                "success": True,
                "response": ai_response["response"],
                "conversation_id": conversation_id,
                "agent_used": ai_response["agent_used"],
                "intent": ai_response["intent"],
                "confidence": ai_response["confidence"],
                "timestamp": ai_response["timestamp"]
            }
            
        except Exception as e:
            logger.error(f"Error processing message: {e}")
            return {
                "success": False,
                "response": "I apologize, but I'm experiencing technical difficulties. Please try again in a moment! 🔧",
                "error": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }
    
    async def get_conversation_history(self, 
                                    user_id: str,
                                    conversation_id: Optional[str] = None,
                                    limit: int = 50) -> Dict[str, Any]:
        """
        Retrieve conversation history for a user.
        
        Args:
            user_id: User identifier
            conversation_id: Optional specific conversation
            limit: Maximum number of messages to return
            
        Returns:
            Dict with conversation history
        """
        try:
            # TODO: Implement MongoDB retrieval
            # For now, return empty structure
            return {
                "success": True,
                "conversations": [],
                "total_count": 0,
                "message": "Conversation history retrieval - implement MongoDB connection"
            }
            
        except Exception as e:
            logger.error(f"Error retrieving conversation history: {e}")
            return {
                "success": False,
                "error": str(e),
                "conversations": []
            }
    
    async def submit_feedback(self,
                            user_id: str,
                            conversation_id: str,
                            message_id: str,
                            rating: int,
                            feedback_text: Optional[str] = None) -> Dict[str, Any]:
        """
        Submit user feedback on AI responses.
        
        Args:
            user_id: User identifier
            conversation_id: Conversation identifier
            message_id: Specific message being rated
            rating: Rating (1-5 scale)
            feedback_text: Optional detailed feedback
            
        Returns:
            Dict with feedback submission result
        """
        try:
            # TODO: Implement MongoDB feedback storage
            logger.info(f"Feedback received: User {user_id}, Rating {rating}")
            
            return {
                "success": True,
                "message": "Thank you for your feedback! It helps us improve. 🙏",
                "feedback_id": str(uuid.uuid4())
            }
            
        except Exception as e:
            logger.error(f"Error submitting feedback: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def get_agent_capabilities(self) -> Dict[str, Any]:
        """
        Get information about available agents and their capabilities.
        
        Returns:
            Dict with agent information for frontend display
        """
        return {
            "success": True,
            "agents": {
                "orchestration": {
                    "name": "Serendib (Orchestration)",
                    "description": "Master coordinator that routes your questions to the right expert",
                    "capabilities": ["Intent classification", "Agent routing", "General conversation"]
                },
                "tourism": {
                    "name": "Ranil (Tourism Expert)",
                    "description": "Your local Sri Lankan tourism guide with 20+ years experience",
                    "capabilities": self.tourism_agent.get_specializations()
                },
                "planning": {
                    "name": "Priya (Planning Assistant)",
                    "description": "Expert trip planner creating perfect Sri Lankan itineraries",
                    "capabilities": self.planning_agent.get_planning_specializations()
                }
            },
            "sample_questions": {
                "tourism": [
                    "Tell me about Sigiriya Rock Fortress",
                    "What are the best beaches in Sri Lanka?",
                    "Recommend local Sri Lankan dishes",
                    "How to get around Kandy?"
                ],
                "planning": [
                    "Plan a 5-day cultural tour",
                    "Create a budget itinerary for 1 week", 
                    "Best route from Colombo to Ella?",
                    "Book activities in Galle Fort area"
                ]
            }
        }
    
    async def _get_conversation_context(self, 
                                     conversation_id: str,
                                     user_id: str) -> Optional[Dict]:
        """
        Retrieve conversation context for better responses.
        
        Args:
            conversation_id: Conversation identifier
            user_id: User identifier
            
        Returns:
            Optional conversation context dict
        """
        try:
            # TODO: Implement MongoDB context retrieval
            # For now, return None - agents will work without context
            return None
            
        except Exception as e:
            logger.error(f"Error getting conversation context: {e}")
            return None
    
    async def _save_conversation(self,
                               user_id: str,
                               conversation_id: str,
                               user_message: str,
                               ai_response: Dict[str, Any],
                               context: Optional[Dict] = None):
        """
        Save conversation to database.
        
        Args:
            user_id: User identifier
            conversation_id: Conversation identifier
            user_message: User's message
            ai_response: AI response data
            context: Optional context data
        """
        try:
            # TODO: Implement MongoDB storage
            logger.info(f"Conversation saved: {conversation_id} for user {user_id}")
            
            # Conversation data structure for MongoDB:
            conversation_data = {
                "conversation_id": conversation_id,
                "user_id": user_id,
                "timestamp": datetime.utcnow(),
                "user_message": user_message,
                "ai_response": ai_response["response"],
                "agent_used": ai_response["agent_used"],
                "intent": ai_response["intent"],
                "confidence": ai_response["confidence"],
                "context": context,
                "platform": "mobile"  # or web
            }
            
            # Save to MongoDB when database is connected
            # await mongodb.conversations.insert_one(conversation_data)
            
        except Exception as e:
            logger.error(f"Error saving conversation: {e}")
    
    def get_system_status(self) -> Dict[str, Any]:
        """
        Get system status for health checks.
        
        Returns:
            Dict with system status information
        """
        return {
            "status": "healthy",
            "agents": {
                "orchestration": "active",
                "tourism_expert": "active", 
                "planning_assistant": "active"
            },
            "model": "gpt-3.5-turbo",
            "version": "2.0-simplified",
            "capabilities": ["tourism_info", "trip_planning", "general_chat"]
        }


# Global service instance
ai_chat_service = None

def get_ai_chat_service() -> SimplifiedAIChatService:
    """Get or create AI chat service singleton."""
    global ai_chat_service
    if ai_chat_service is None:
        ai_chat_service = SimplifiedAIChatService()
    return ai_chat_service