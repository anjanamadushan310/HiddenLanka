"""
AI Chat Service - Orchestrates the agentic AI system and manages conversations.
"""
import uuid
import json
from typing import Dict, List, Any, Optional
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.orchestration_agent import OrchestrationAgent
from app.schemas.ai_chat import ChatResponse, ConversationHistory, ChatMessage, MessageRole
from app.database.connection import get_mongo_database, get_redis_client
import structlog

logger = structlog.get_logger()


class AIChatService:
    """
    Service class for managing AI chat conversations and coordinating the agentic system.
    
    This service:
    1. Manages conversation persistence (MongoDB)
    2. Coordinates the orchestration agent
    3. Handles conversation history and context
    4. Manages caching for performance (Redis)
    5. Tracks user interactions and feedback
    """
    
    def __init__(self, db: AsyncSession):
        self.db = db
        self.orchestration_agent = OrchestrationAgent()
    
    async def process_message(
        self,
        user_id: int,
        message: str,
        conversation_id: str = None,
        context: Dict[str, Any] = None
    ) -> ChatResponse:
        """
        Process user message through the agentic AI system.
        
        Args:
            user_id: User identifier
            message: User message content
            conversation_id: Existing conversation ID (optional)
            context: Additional context information
            
        Returns:
            Complete chat response with AI recommendations
        """
        try:
            # Generate conversation ID if not provided
            if not conversation_id:
                conversation_id = str(uuid.uuid4())
            
            # Get user context for personalization
            user_context = await self._get_user_context(user_id)
            if context:
                user_context.update(context)
            
            # Process through orchestration agent
            ai_response = await self.orchestration_agent.process_message(
                user_message=message,
                user_id=user_id,
                conversation_id=conversation_id,
                user_context=user_context
            )
            
            # Create chat response object
            chat_response = ChatResponse(
                message_id=ai_response["message_id"],
                conversation_id=ai_response["conversation_id"],
                response=ai_response["response"],
                agent_responses=ai_response["agent_responses"],
                recommendations=ai_response["recommendations"],
                journey_plan=ai_response["journey_plan"],
                suggested_questions=ai_response["suggested_questions"],
                timestamp=ai_response["timestamp"]
            )
            
            # Save conversation to MongoDB
            await self._save_conversation_message(
                conversation_id=conversation_id,
                user_id=user_id,
                user_message=message,
                ai_response=chat_response
            )
            
            # Cache response for quick access
            await self._cache_response(conversation_id, chat_response)
            
            # Update user interaction history
            await self._update_user_interactions(user_id, message, chat_response)
            
            logger.info(f"AI chat processed successfully for user {user_id}")
            return chat_response
            
        except Exception as e:
            logger.error(f"AI chat processing failed: {e}")
            # Return error response
            return await self._create_error_response(conversation_id, user_id)
    
    async def get_user_conversations(
        self,
        user_id: int,
        skip: int = 0,
        limit: int = 20
    ) -> List[ConversationHistory]:
        """
        Get user's conversation history.
        
        Args:
            user_id: User identifier
            skip: Number of conversations to skip
            limit: Maximum conversations to return
            
        Returns:
            List of conversation summaries
        """
        try:
            mongo_db = await get_mongo_database()
            
            # Query conversations from MongoDB
            cursor = mongo_db.conversations.find(
                {"user_id": user_id}
            ).sort("updated_at", -1).skip(skip).limit(limit)
            
            conversations = []
            async for conv_doc in cursor:
                conversation = ConversationHistory(
                    id=conv_doc["_id"],
                    title=conv_doc.get("title", "Conversation"),
                    messages=[
                        ChatMessage(
                            id=msg.get("id"),
                            role=MessageRole(msg["role"]),
                            content=msg["content"],
                            timestamp=msg.get("timestamp")
                        )
                        for msg in conv_doc.get("messages", [])
                    ],
                    created_at=conv_doc["created_at"],
                    updated_at=conv_doc["updated_at"]
                )
                conversations.append(conversation)
            
            return conversations
            
        except Exception as e:
            logger.error(f"Failed to get conversations for user {user_id}: {e}")
            return []
    
    async def get_conversation(
        self,
        conversation_id: str,
        user_id: int
    ) -> Optional[ConversationHistory]:
        """
        Get specific conversation with full message history.
        
        Args:
            conversation_id: Conversation identifier
            user_id: User identifier
            
        Returns:
            Full conversation history or None if not found
        """
        try:
            mongo_db = await get_mongo_database()
            
            # Find conversation in MongoDB
            conv_doc = await mongo_db.conversations.find_one({
                "_id": conversation_id,
                "user_id": user_id
            })
            
            if not conv_doc:
                return None
            
            return ConversationHistory(
                id=conv_doc["_id"],
                title=conv_doc.get("title", "Conversation"),
                messages=[
                    ChatMessage(
                        id=msg.get("id"),
                        role=MessageRole(msg["role"]),
                        content=msg["content"],
                        timestamp=msg.get("timestamp")
                    )
                    for msg in conv_doc.get("messages", [])
                ],
                created_at=conv_doc["created_at"],
                updated_at=conv_doc["updated_at"]
            )
            
        except Exception as e:
            logger.error(f"Failed to get conversation {conversation_id}: {e}")
            return None
    
    async def delete_conversation(
        self,
        conversation_id: str,
        user_id: int
    ) -> bool:
        """
        Delete a conversation.
        
        Args:
            conversation_id: Conversation identifier
            user_id: User identifier
            
        Returns:
            True if deleted successfully, False otherwise
        """
        try:
            mongo_db = await get_mongo_database()
            
            # Delete from MongoDB
            result = await mongo_db.conversations.delete_one({
                "_id": conversation_id,
                "user_id": user_id
            })
            
            # Clear from cache
            redis_client = await get_redis_client()
            if redis_client:
                await redis_client.delete(f"conversation:{conversation_id}")
            
            return result.deleted_count > 0
            
        except Exception as e:
            logger.error(f"Failed to delete conversation {conversation_id}: {e}")
            return False
    
    async def get_quick_suggestions(self, user_id: int) -> List[str]:
        """
        Get personalized quick suggestions for conversation starters.
        
        Args:
            user_id: User identifier
            
        Returns:
            List of suggested conversation starters
        """
        try:
            # Get user preferences for personalization
            user_context = await self._get_user_context(user_id)
            
            # Base suggestions
            base_suggestions = [
                "What are some authentic cultural activities in Kandy?",
                "Plan a 3-day adventure tour in Sri Lanka",
                "Find traditional cooking classes near Colombo",
                "Recommend hidden gems in Ella",
                "What's the best time to visit Sigiriya?"
            ]
            
            # Personalize based on user context
            if user_context.get("travel_style") == "cultural":
                return [
                    "Show me traditional temples and cultural sites",
                    "Find authentic local festivals and ceremonies", 
                    "Recommend cultural workshops and classes",
                    "What are must-visit heritage sites?",
                    "Find traditional arts and crafts experiences"
                ]
            elif user_context.get("travel_style") == "adventure":
                return [
                    "Plan hiking trails and outdoor adventures",
                    "Find wildlife safari opportunities",
                    "Recommend water sports and beach activities",
                    "What are the best trekking routes?",
                    "Find extreme sports and adrenaline activities"
                ]
            
            return base_suggestions
            
        except Exception as e:
            logger.error(f"Failed to generate suggestions for user {user_id}: {e}")
            return [
                "What can you help me discover in Sri Lanka?",
                "Plan my perfect Sri Lankan adventure",
                "Show me hidden gems and local experiences",
                "What activities match my interests?",
                "Help me create an itinerary"
            ]
    
    async def submit_feedback(
        self,
        user_id: int,
        conversation_id: str,
        message_id: str,
        rating: int,
        feedback: str = None
    ) -> None:
        """
        Submit user feedback for AI responses.
        
        Args:
            user_id: User identifier
            conversation_id: Conversation identifier
            message_id: Message identifier
            rating: Rating from 1-5
            feedback: Optional text feedback
        """
        try:
            mongo_db = await get_mongo_database()
            
            # Store feedback in MongoDB
            feedback_doc = {
                "user_id": user_id,
                "conversation_id": conversation_id,
                "message_id": message_id,
                "rating": rating,
                "feedback": feedback,
                "timestamp": datetime.utcnow()
            }
            
            await mongo_db.feedback.insert_one(feedback_doc)
            
            # TODO: Send feedback to recommendation agent for learning
            await self.orchestration_agent.recommendation_agent.learn_from_feedback(
                user_id, message_id, rating, feedback
            )
            
            logger.info(f"Feedback submitted: user={user_id}, rating={rating}")
            
        except Exception as e:
            logger.error(f"Failed to submit feedback: {e}")
    
    async def _get_user_context(self, user_id: int) -> Dict[str, Any]:
        """Get user context for personalization."""
        
        # TODO: Implement user profile and preference retrieval
        # For now, return sample context
        
        return {
            "user_id": user_id,
            "travel_style": "cultural",
            "interests": ["temples", "local food", "nature"],
            "previous_conversations": [],
            "location_preferences": ["Kandy", "Ella", "Galle"],
            "budget_range": "moderate"
        }
    
    async def _save_conversation_message(
        self,
        conversation_id: str,
        user_id: int,
        user_message: str,
        ai_response: ChatResponse
    ) -> None:
        """Save conversation message to MongoDB."""
        
        try:
            mongo_db = await get_mongo_database()
            
            # Create message objects
            user_msg = {
                "id": str(uuid.uuid4()),
                "role": "user",
                "content": user_message,
                "timestamp": datetime.utcnow()
            }
            
            ai_msg = {
                "id": ai_response.message_id,
                "role": "assistant", 
                "content": ai_response.response,
                "timestamp": ai_response.timestamp,
                "metadata": {
                    "recommendations": [rec.dict() for rec in ai_response.recommendations],
                    "journey_plan": ai_response.journey_plan.dict() if ai_response.journey_plan else None,
                    "agent_responses": [resp.dict() for resp in ai_response.agent_responses]
                }
            }
            
            # Update or create conversation
            await mongo_db.conversations.update_one(
                {"_id": conversation_id},
                {
                    "$setOnInsert": {
                        "user_id": user_id,
                        "title": user_message[:50] + "..." if len(user_message) > 50 else user_message,
                        "created_at": datetime.utcnow()
                    },
                    "$push": {"messages": {"$each": [user_msg, ai_msg]}},
                    "$set": {"updated_at": datetime.utcnow()}
                },
                upsert=True
            )
            
        except Exception as e:
            logger.error(f"Failed to save conversation message: {e}")
    
    async def _cache_response(self, conversation_id: str, response: ChatResponse) -> None:
        """Cache response in Redis for quick access."""
        
        try:
            redis_client = await get_redis_client()
            if redis_client:
                await redis_client.setex(
                    f"response:{response.message_id}",
                    3600,  # 1 hour TTL
                    json.dumps(response.dict(), default=str)
                )
        except Exception as e:
            logger.error(f"Failed to cache response: {e}")
    
    async def _update_user_interactions(
        self,
        user_id: int,
        user_message: str,
        ai_response: ChatResponse
    ) -> None:
        """Update user interaction history for personalization."""
        
        try:
            # TODO: Implement user interaction tracking
            # This would be used for improving personalization
            
            interaction_data = {
                "user_id": user_id,
                "message_type": "chat",
                "user_input": user_message,
                "ai_recommendations": len(ai_response.recommendations),
                "timestamp": datetime.utcnow()
            }
            
            # Store interaction data for analytics and personalization
            logger.info(f"User interaction recorded: {user_id}")
            
        except Exception as e:
            logger.error(f"Failed to update user interactions: {e}")
    
    async def _create_error_response(
        self,
        conversation_id: str = None,
        user_id: int = None
    ) -> ChatResponse:
        """Create error response when processing fails."""
        
        return ChatResponse(
            message_id=str(uuid.uuid4()),
            conversation_id=conversation_id or str(uuid.uuid4()),
            response="I apologize, but I'm experiencing some technical difficulties. Please try again or rephrase your question. I'm here to help you discover amazing experiences in Sri Lanka!",
            agent_responses=[],
            recommendations=[],
            journey_plan=None,
            suggested_questions=[
                "What are popular activities in Colombo?",
                "Help me plan a cultural tour",
                "Find adventure activities in Sri Lanka",
                "What can HiddenLanka help me with?"
            ],
            timestamp=datetime.utcnow()
        )