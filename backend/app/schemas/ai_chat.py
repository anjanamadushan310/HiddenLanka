"""
AI Chat schemas for request/response models.
"""
from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel
from enum import Enum


class MessageRole(str, Enum):
    """Message role enumeration."""
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class AgentType(str, Enum):
    """AI Agent type enumeration."""
    ORCHESTRATION = "orchestration"
    JOURNEY_TRACKING = "journey_tracking"
    RECOMMENDATION = "recommendation"


class ChatMessage(BaseModel):
    """Individual chat message model."""
    id: Optional[str] = None
    role: MessageRole
    content: str
    agent_type: Optional[AgentType] = None
    metadata: Optional[Dict[str, Any]] = {}
    timestamp: Optional[datetime] = None


class ChatRequest(BaseModel):
    """Chat request model."""
    message: str
    conversation_id: Optional[str] = None
    context: Optional[Dict[str, Any]] = {}
    

class ActivityRecommendation(BaseModel):
    """Activity recommendation from AI."""
    id: Optional[int] = None
    title: str
    description: str
    location: str
    price_range: Optional[str] = None
    duration: Optional[str] = None
    category: str
    rating: Optional[float] = None
    confidence_score: float
    reasons: List[str] = []


class ItineraryItem(BaseModel):
    """Itinerary item from journey agent."""
    day: int
    time: str
    activity: str
    location: str
    duration: str
    notes: Optional[str] = None
    estimated_cost: Optional[str] = None


class JourneyPlan(BaseModel):
    """Journey plan from journey tracking agent."""
    duration: str
    total_days: int
    items: List[ItineraryItem]
    transportation: List[str] = []
    estimated_budget: Optional[str] = None
    tips: List[str] = []


class AIResponse(BaseModel):
    """AI agent response model."""
    agent_type: AgentType
    content: str
    confidence: float
    recommendations: List[ActivityRecommendation] = []
    journey_plan: Optional[JourneyPlan] = None
    metadata: Dict[str, Any] = {}


class ChatResponse(BaseModel):
    """Complete chat response model."""
    message_id: str
    conversation_id: str
    response: str
    agent_responses: List[AIResponse] = []
    recommendations: List[ActivityRecommendation] = []
    journey_plan: Optional[JourneyPlan] = None
    suggested_questions: List[str] = []
    timestamp: datetime


class ConversationSummary(BaseModel):
    """Conversation summary model."""
    id: str
    title: str
    last_message: str
    message_count: int
    created_at: datetime
    updated_at: datetime


class ConversationHistory(BaseModel):
    """Full conversation history model."""
    id: str
    title: str
    messages: List[ChatMessage]
    created_at: datetime
    updated_at: datetime


class AIFeedback(BaseModel):
    """AI feedback model."""
    conversation_id: str
    message_id: str
    rating: int  # 1-5
    feedback: Optional[str] = None
    user_id: int


class IntentClassification(BaseModel):
    """Intent classification result."""
    intent: str
    confidence: float
    entities: Dict[str, Any] = {}
    suggested_agent: AgentType