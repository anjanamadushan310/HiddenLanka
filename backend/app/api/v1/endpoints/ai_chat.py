"""
AI Chat endpoints for the agentic AI system.
"""
from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.connection import get_postgres_session
from app.schemas.ai_chat import ChatMessage, ChatRequest, ChatResponse, ConversationHistory
from app.services.ai_chat_service import AIChatService
from app.api.dependencies import get_current_user
from app.models.user import User
import structlog

logger = structlog.get_logger()

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def chat_with_ai(
    chat_request: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_postgres_session)
) -> Any:
    """
    Send a message to the agentic AI system.
    
    The orchestration agent will:
    1. Analyze the user's intent
    2. Route to appropriate sub-agents (Journey Tracking or Recommendation)
    3. Coordinate responses and return comprehensive answer
    
    Args:
        chat_request: User message and conversation context
        current_user: Authenticated user
        db: Database session
        
    Returns:
        AI response with recommendations and actions
    """
    ai_service = AIChatService(db)
    
    try:
        # Process message through agentic AI system
        response = await ai_service.process_message(
            user_id=current_user.id,
            message=chat_request.message,
            conversation_id=chat_request.conversation_id,
            context=chat_request.context
        )
        
        logger.info(f"AI chat processed for user {current_user.id}")
        return response
        
    except Exception as e:
        logger.error(f"AI chat processing failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="AI processing failed"
        )


@router.get("/conversations", response_model=List[ConversationHistory])
async def get_user_conversations(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_postgres_session),
    skip: int = 0,
    limit: int = 20
) -> Any:
    """
    Get user's conversation history.
    
    Args:
        current_user: Authenticated user
        db: Database session
        skip: Number of conversations to skip
        limit: Maximum number of conversations to return
        
    Returns:
        List of user's conversations
    """
    ai_service = AIChatService(db)
    
    try:
        conversations = await ai_service.get_user_conversations(
            user_id=current_user.id,
            skip=skip,
            limit=limit
        )
        
        return conversations
        
    except Exception as e:
        logger.error(f"Failed to get conversations for user {current_user.id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve conversations"
        )


@router.get("/conversations/{conversation_id}", response_model=ConversationHistory)
async def get_conversation(
    conversation_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_postgres_session)
) -> Any:
    """
    Get specific conversation with full message history.
    
    Args:
        conversation_id: Conversation UUID
        current_user: Authenticated user
        db: Database session
        
    Returns:
        Conversation with all messages
    """
    ai_service = AIChatService(db)
    
    try:
        conversation = await ai_service.get_conversation(
            conversation_id=conversation_id,
            user_id=current_user.id
        )
        
        if not conversation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Conversation not found"
            )
        
        return conversation
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get conversation {conversation_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve conversation"
        )


@router.delete("/conversations/{conversation_id}")
async def delete_conversation(
    conversation_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_postgres_session)
) -> Any:
    """
    Delete a conversation.
    
    Args:
        conversation_id: Conversation UUID
        current_user: Authenticated user
        db: Database session
        
    Returns:
        Deletion confirmation
    """
    ai_service = AIChatService(db)
    
    try:
        success = await ai_service.delete_conversation(
            conversation_id=conversation_id,
            user_id=current_user.id
        )
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Conversation not found"
            )
        
        return {"message": "Conversation deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete conversation {conversation_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete conversation"
        )


@router.post("/suggestions", response_model=List[str])
async def get_quick_suggestions(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_postgres_session)
) -> Any:
    """
    Get quick conversation starters and suggestions based on user profile.
    
    Args:
        current_user: Authenticated user
        db: Database session
        
    Returns:
        List of suggested conversation starters
    """
    ai_service = AIChatService(db)
    
    try:
        suggestions = await ai_service.get_quick_suggestions(current_user.id)
        return suggestions
        
    except Exception as e:
        logger.error(f"Failed to get suggestions for user {current_user.id}: {e}")
        return [
            "What are some authentic cultural activities in Kandy?",
            "Plan a 3-day adventure tour in Sri Lanka",
            "Find traditional cooking classes near Colombo",
            "Recommend hidden gems in Ella",
            "What's the best time to visit Sigiriya?"
        ]


@router.post("/feedback")
async def submit_ai_feedback(
    conversation_id: str,
    message_id: str,
    rating: int,
    feedback: str = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_postgres_session)
) -> Any:
    """
    Submit feedback for AI responses to improve the system.
    
    Args:
        conversation_id: Conversation UUID
        message_id: Message UUID
        rating: Rating from 1-5
        feedback: Optional text feedback
        current_user: Authenticated user
        db: Database session
        
    Returns:
        Feedback submission confirmation
    """
    ai_service = AIChatService(db)
    
    try:
        await ai_service.submit_feedback(
            user_id=current_user.id,
            conversation_id=conversation_id,
            message_id=message_id,
            rating=rating,
            feedback=feedback
        )
        
        return {"message": "Feedback submitted successfully"}
        
    except Exception as e:
        logger.error(f"Failed to submit feedback: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to submit feedback"
        )