"""
Orchestration Agent - Master coordinator for the agentic AI system.

This agent:
1. Analyzes user intent and classifies requests
2. Routes queries to appropriate sub-agents
3. Coordinates responses from multiple agents
4. Synthesizes final responses with quality control
5. Learns from interactions to improve routing decisions
"""
import asyncio
import json
import uuid
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime

from langchain.agents import AgentExecutor, create_openai_functions_agent
from langchain.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, AIMessage, SystemMessage
from langchain.memory import ConversationBufferMemory

from app.core.config import settings
from app.schemas.ai_chat import (
    AgentType, IntentClassification, AIResponse, 
    ActivityRecommendation, JourneyPlan
)
from app.ai.journey_agent import JourneyTrackingAgent
from app.ai.recommendation_agent import RecommendationAgent
from app.ai.knowledge_graph import Neo4jKnowledgeGraph
import structlog

logger = structlog.get_logger()


class OrchestrationAgent:
    """
    Master orchestration agent that coordinates all AI sub-agents.
    
    This agent acts as the central intelligence that:
    - Understands user intent and context
    - Routes requests to specialized agents
    - Coordinates multi-agent responses  
    - Ensures response quality and coherence
    - Manages conversation state and memory
    """
    
    def __init__(self):
        self.llm = ChatOpenAI(
            model=settings.AI_MODEL,
            temperature=settings.TEMPERATURE,
            max_tokens=settings.MAX_TOKENS,
            openai_api_key=settings.OPENAI_API_KEY
        )
        
        # Initialize sub-agents
        self.journey_agent = JourneyTrackingAgent()
        self.recommendation_agent = RecommendationAgent()
        self.knowledge_graph = Neo4jKnowledgeGraph()
        
        # Conversation memory
        self.conversations: Dict[str, ConversationBufferMemory] = {}
        
        # Intent classification prompt
        self.intent_prompt = ChatPromptTemplate.from_messages([
            ("system", self._get_intent_classification_prompt()),
            ("human", "{input}")
        ])
    
    def _get_intent_classification_prompt(self) -> str:
        """Get the system prompt for intent classification."""
        return """
        You are an AI intent classifier for HiddenLanka, a Sri Lankan tourism platform.
        
        Your task is to analyze user messages and classify their intent to route to the appropriate agent:
        
        AGENT TYPES:
        1. JOURNEY_TRACKING: Itinerary planning, trip management, schedule optimization, location tracking
        2. RECOMMENDATION: Activity suggestions, cultural experiences, hidden gems, personalized recommendations
        3. GENERAL: General questions, greetings, platform information
        
        CLASSIFICATION RULES:
        - If user asks about planning, scheduling, itinerary, or trip management → JOURNEY_TRACKING
        - If user asks for recommendations, activities, places to visit, experiences → RECOMMENDATION  
        - If user asks both planning AND recommendations → BOTH (coordinate multiple agents)
        - If unclear or general → GENERAL
        
        ENTITIES TO EXTRACT:
        - location: Geographic locations in Sri Lanka
        - duration: Trip duration (days, hours)
        - activity_type: Cultural, adventure, culinary, historical, etc.
        - group_size: Number of travelers
        - budget: Budget range or constraints
        - interests: Specific interests or preferences
        - travel_style: Adventure, cultural, relaxation, etc.
        
        Respond in JSON format:
        {
            "intent": "JOURNEY_TRACKING|RECOMMENDATION|BOTH|GENERAL",
            "confidence": 0.0-1.0,
            "entities": {
                "location": ["location1", "location2"],
                "duration": "3 days",
                "activity_type": ["cultural", "adventure"],
                "group_size": "2 people",
                "budget": "moderate",
                "interests": ["temples", "cooking"],
                "travel_style": "cultural"
            },
            "suggested_agents": ["journey_tracking", "recommendation"]
        }
        """
    
    async def classify_intent(self, user_message: str, user_context: Dict[str, Any] = None) -> IntentClassification:
        """
        Classify user intent to determine which agents to engage.
        
        Args:
            user_message: User's input message
            user_context: Additional context (location, preferences, etc.)
            
        Returns:
            Intent classification with confidence and extracted entities
        """
        try:
            # Add context to the message if available
            enhanced_message = user_message
            if user_context:
                context_str = f"\nUser Context: {json.dumps(user_context, indent=2)}"
                enhanced_message += context_str
            
            # Get LLM classification
            response = await self.llm.ainvoke(
                self.intent_prompt.format_messages(input=enhanced_message)
            )
            
            # Parse JSON response
            classification_data = json.loads(response.content)
            
            # Determine primary agent
            intent = classification_data.get("intent", "GENERAL")
            if intent == "BOTH":
                suggested_agent = AgentType.ORCHESTRATION  # Coordinate both
            elif intent == "JOURNEY_TRACKING":
                suggested_agent = AgentType.JOURNEY_TRACKING
            elif intent == "RECOMMENDATION":
                suggested_agent = AgentType.RECOMMENDATION
            else:
                suggested_agent = AgentType.ORCHESTRATION
            
            return IntentClassification(
                intent=intent,
                confidence=classification_data.get("confidence", 0.8),
                entities=classification_data.get("entities", {}),
                suggested_agent=suggested_agent
            )
            
        except Exception as e:
            logger.error(f"Intent classification failed: {e}")
            # Fallback to general classification
            return IntentClassification(
                intent="GENERAL",
                confidence=0.5,
                entities={},
                suggested_agent=AgentType.ORCHESTRATION
            )
    
    async def coordinate_agents(
        self, 
        user_message: str, 
        classification: IntentClassification,
        user_id: int,
        conversation_id: str
    ) -> List[AIResponse]:
        """
        Coordinate multiple agents based on intent classification.
        
        Args:
            user_message: User's input message
            classification: Intent classification result
            user_id: User identifier
            conversation_id: Conversation identifier
            
        Returns:
            List of responses from coordinated agents
        """
        agent_responses = []
        
        try:
            # Execute agents based on classification
            if classification.intent in ["JOURNEY_TRACKING", "BOTH"]:
                journey_response = await self.journey_agent.process_request(
                    user_message=user_message,
                    entities=classification.entities,
                    user_id=user_id,
                    conversation_id=conversation_id
                )
                agent_responses.append(journey_response)
            
            if classification.intent in ["RECOMMENDATION", "BOTH"]:
                recommendation_response = await self.recommendation_agent.process_request(
                    user_message=user_message,
                    entities=classification.entities,
                    user_id=user_id,
                    conversation_id=conversation_id
                )
                agent_responses.append(recommendation_response)
            
            # If no specific agents or general query
            if classification.intent == "GENERAL" or not agent_responses:
                general_response = await self._handle_general_query(
                    user_message, classification.entities
                )
                agent_responses.append(general_response)
            
            return agent_responses
            
        except Exception as e:
            logger.error(f"Agent coordination failed: {e}")
            return [await self._create_fallback_response()]
    
    async def synthesize_response(
        self, 
        user_message: str,
        agent_responses: List[AIResponse],
        classification: IntentClassification
    ) -> str:
        """
        Synthesize final response from multiple agent responses.
        
        Args:
            user_message: Original user message
            agent_responses: Responses from coordinated agents
            classification: Original intent classification
            
        Returns:
            Synthesized natural language response
        """
        if len(agent_responses) == 1:
            return agent_responses[0].content
        
        try:
            # Create synthesis prompt
            synthesis_prompt = f"""
            You are synthesizing responses from multiple AI agents for HiddenLanka tourism platform.
            
            User Query: "{user_message}"
            Intent: {classification.intent}
            
            Agent Responses:
            """
            
            for i, response in enumerate(agent_responses, 1):
                synthesis_prompt += f"\n{i}. {response.agent_type.value.upper()} Agent: {response.content}"
            
            synthesis_prompt += """
            
            Create a cohesive, natural response that:
            1. Addresses the user's query comprehensively
            2. Integrates information from all agents smoothly
            3. Maintains a helpful, enthusiastic tone about Sri Lankan tourism
            4. Provides clear next steps or call-to-action
            5. Is conversational and engaging
            
            Response:"""
            
            response = await self.llm.ainvoke([HumanMessage(content=synthesis_prompt)])
            return response.content
            
        except Exception as e:
            logger.error(f"Response synthesis failed: {e}")
            # Fallback to concatenated responses
            return " ".join([resp.content for resp in agent_responses])
    
    async def process_message(
        self,
        user_message: str,
        user_id: int,
        conversation_id: str = None,
        user_context: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Main entry point for processing user messages through the agentic system.
        
        Args:
            user_message: User's input message
            user_id: User identifier
            conversation_id: Conversation identifier (optional)
            user_context: Additional user context
            
        Returns:
            Complete response with agent outputs and synthesized response
        """
        try:
            # Generate conversation ID if not provided
            if not conversation_id:
                conversation_id = str(uuid.uuid4())
            
            # Step 1: Classify intent
            classification = await self.classify_intent(user_message, user_context)
            logger.info(f"Intent classified: {classification.intent} (confidence: {classification.confidence})")
            
            # Step 2: Coordinate agents
            agent_responses = await self.coordinate_agents(
                user_message, classification, user_id, conversation_id
            )
            
            # Step 3: Synthesize final response
            final_response = await self.synthesize_response(
                user_message, agent_responses, classification
            )
            
            # Step 4: Extract recommendations and journey plans
            recommendations = []
            journey_plan = None
            
            for response in agent_responses:
                if response.recommendations:
                    recommendations.extend(response.recommendations)
                if response.journey_plan:
                    journey_plan = response.journey_plan
            
            # Step 5: Generate suggested follow-up questions
            suggested_questions = await self._generate_suggested_questions(
                classification, agent_responses
            )
            
            return {
                "message_id": str(uuid.uuid4()),
                "conversation_id": conversation_id,
                "response": final_response,
                "agent_responses": agent_responses,
                "recommendations": recommendations,
                "journey_plan": journey_plan,
                "suggested_questions": suggested_questions,
                "timestamp": datetime.utcnow()
            }
            
        except Exception as e:
            logger.error(f"Message processing failed: {e}")
            return await self._create_error_response(conversation_id)
    
    async def _handle_general_query(self, user_message: str, entities: Dict[str, Any]) -> AIResponse:
        """Handle general queries that don't require specific agents."""
        
        general_prompt = f"""
        You are a helpful AI assistant for HiddenLanka, Sri Lanka's premier tourism platform.
        
        User Query: "{user_message}"
        
        Provide a helpful, informative response about:
        - Sri Lankan tourism and culture
        - How HiddenLanka platform works
        - General travel advice for Sri Lanka
        - Platform features and capabilities
        
        Keep the response engaging and encourage the user to explore Sri Lankan experiences.
        """
        
        try:
            response = await self.llm.ainvoke([HumanMessage(content=general_prompt)])
            
            return AIResponse(
                agent_type=AgentType.ORCHESTRATION,
                content=response.content,
                confidence=0.8,
                metadata={"query_type": "general", "entities": entities}
            )
            
        except Exception as e:
            logger.error(f"General query handling failed: {e}")
            return await self._create_fallback_response()
    
    async def _generate_suggested_questions(
        self, 
        classification: IntentClassification, 
        agent_responses: List[AIResponse]
    ) -> List[str]:
        """Generate contextual follow-up questions."""
        
        base_questions = [
            "What are some hidden gems in this area?",
            "Can you suggest activities for my group size?",
            "What's the best time to visit these places?",
            "How much should I budget for this trip?",
            "What local customs should I be aware of?"
        ]
        
        # Customize based on intent and responses
        if classification.intent == "JOURNEY_TRACKING":
            return [
                "Can you optimize my travel route?",
                "What transportation options are available?",
                "How can I track my journey progress?",
                "What should I pack for this itinerary?",
                "Are there any seasonal considerations?"
            ]
        elif classification.intent == "RECOMMENDATION":
            return [
                "Show me more activities like these",
                "What other cultural experiences are nearby?",
                "Can you find family-friendly alternatives?",
                "What do other travelers recommend?",
                "Are there any special events happening?"
            ]
        
        return base_questions[:3]  # Return first 3 as default
    
    async def _create_fallback_response(self) -> AIResponse:
        """Create a fallback response when agents fail."""
        return AIResponse(
            agent_type=AgentType.ORCHESTRATION,
            content="I'm here to help you discover amazing experiences in Sri Lanka! You can ask me about activities, plan your itinerary, or get personalized recommendations based on your interests.",
            confidence=0.6,
            metadata={"fallback": True}
        )
    
    async def _create_error_response(self, conversation_id: str = None) -> Dict[str, Any]:
        """Create an error response when processing fails."""
        return {
            "message_id": str(uuid.uuid4()),
            "conversation_id": conversation_id or str(uuid.uuid4()),
            "response": "I apologize, but I'm experiencing some technical difficulties. Please try rephrasing your question or contact our support team.",
            "agent_responses": [],
            "recommendations": [],
            "journey_plan": None,
            "suggested_questions": [
                "What can HiddenLanka help me with?",
                "How do I plan a trip to Sri Lanka?",
                "What are popular activities in Colombo?"
            ],
            "timestamp": datetime.utcnow()
        }