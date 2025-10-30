# HiddenLanka Architecture Diagram - Eraser AI Specification

## Professional System Architecture Diagram

Use this specification in **Eraser AI** to generate a professional architecture diagram for HiddenLanka.

### Eraser AI Diagram Code

```yaml
# HiddenLanka AI-Powered Tourism Platform Architecture
title: HiddenLanka - Agentic AI Tourism Platform Architecture
direction: TB

# Client Layer
mobile_app [icon: smartphone, color: blue]:
  title: Mobile App
  subtitle: React Native + Expo Go
  description: Traveler Interface
  
web_dashboard [icon: monitor, color: blue]:
  title: Web Dashboard  
  subtitle: Next.js + React
  description: Host & Admin Portal

# API Gateway Layer
api_gateway [icon: gateway, color: orange]:
  title: API Gateway
  subtitle: Kong / GCP API Gateway
  description: Auth, Rate Limiting, Load Balancing

# Agentic AI Layer (Core Innovation)
orchestration_agent [icon: brain, color: purple]:
  title: Orchestration Agent
  subtitle: LangChain + Vertex AI
  description: Master AI Coordinator
  
journey_agent [icon: route, color: green]:
  title: Journey Tracking Agent
  subtitle: Itinerary & Progress Management
  description: Real-time Travel Assistant
  
recommendation_agent [icon: recommend, color: green]:
  title: Recommendation Agent  
  subtitle: Activity & Cultural Discovery
  description: Personalized AI Suggestions

# Microservices Layer
auth_service [icon: lock, color: red]:
  title: Auth Service
  subtitle: Node.js + JWT
  description: Authentication & Authorization
  
user_service [icon: user, color: red]:
  title: User Service
  subtitle: Node.js + Express
  description: Profile & Preferences
  
activity_service [icon: star, color: cyan]:
  title: Activity Service
  subtitle: Node.js + Express  
  description: Activity Catalog & Management
  
booking_service [icon: calendar, color: cyan]:
  title: Booking Service
  subtitle: Node.js + Express
  description: Reservation & Lifecycle
  
payment_service [icon: credit-card, color: yellow]:
  title: Payment Service
  subtitle: Node.js + Stripe
  description: Payments & Payouts
  
ai_chat_service [icon: chat, color: purple]:
  title: AI Chat Service
  subtitle: Python FastAPI
  description: NLP & Conversation
  
search_service [icon: search, color: gray]:
  title: Search Service
  subtitle: Node.js + Elasticsearch  
  description: Intelligent Discovery

# Database Layer
postgres [icon: database, color: blue]:
  title: PostgreSQL
  subtitle: Primary RDBMS
  description: Users, Activities, Bookings
  
neo4j [icon: graph, color: green]:
  title: Neo4j Graph DB
  subtitle: Knowledge Ontology
  description: Sri Lankan Tourism Domain
  
mongodb [icon: database, color: green]:
  title: MongoDB
  subtitle: Document Store
  description: Chat Logs, AI Training Data
  
redis [icon: memory, color: red]:
  title: Redis Cache
  subtitle: In-Memory Store
  description: Sessions, Hot Data
  
elasticsearch [icon: search, color: orange]:
  title: Elasticsearch
  subtitle: Search Engine
  description: Activity Discovery

# External Services
vertex_ai [icon: cloud, color: purple]:
  title: Google Vertex AI
  subtitle: ML Platform
  description: LLM & AI Models
  
firebase [icon: fire, color: orange]:
  title: Firebase
  subtitle: Google Cloud
  description: Auth, Storage, Push
  
stripe [icon: payment, color: blue]:
  title: Stripe
  subtitle: Payment Platform  
  description: Global Payment Processing
  
maps_api [icon: map, color: green]:
  title: Google Maps API
  subtitle: Location Services
  description: Geo & Navigation

# Infrastructure
gcp [icon: cloud, color: blue]:
  title: Google Cloud Platform
  subtitle: Cloud Infrastructure
  description: Compute, Storage, Networking

# Connections - Client to API Gateway
mobile_app --> api_gateway: HTTPS/REST
web_dashboard --> api_gateway: HTTPS/REST

# API Gateway to AI System
api_gateway --> orchestration_agent: AI Requests
api_gateway --> ai_chat_service: Chat Requests

# Agentic AI Orchestration
orchestration_agent --> journey_agent: Journey Queries
orchestration_agent --> recommendation_agent: Recommendation Queries
journey_agent --> neo4j: Knowledge Graph
recommendation_agent --> neo4j: Sri Lankan Tourism Data
orchestration_agent --> vertex_ai: LLM Processing

# API Gateway to Microservices
api_gateway --> auth_service: Authentication
api_gateway --> user_service: User Management
api_gateway --> activity_service: Activity Operations
api_gateway --> booking_service: Booking Operations
api_gateway --> payment_service: Payment Processing
api_gateway --> search_service: Search Queries

# Microservice Interdependencies
booking_service --> activity_service: Activity Details
booking_service --> payment_service: Payment Processing
booking_service --> user_service: User Information
activity_service --> search_service: Search Indexing
user_service --> auth_service: User Authentication
ai_chat_service --> orchestration_agent: AI Coordination

# Database Connections
auth_service --> postgres: User Credentials
user_service --> postgres: User Profiles
activity_service --> postgres: Activity Data
booking_service --> postgres: Booking Records
payment_service --> postgres: Payment Transactions
ai_chat_service --> mongodb: Chat Conversations
search_service --> elasticsearch: Search Indices
orchestration_agent --> neo4j: Knowledge Graph
journey_agent --> postgres: Itinerary Data
recommendation_agent --> neo4j: Tourism Ontology

# Cache Connections
user_service --> redis: Profile Cache
activity_service --> redis: Hot Activities
booking_service --> redis: Availability Cache
api_gateway --> redis: Rate Limiting

# External Service Integrations
auth_service --> firebase: Social Authentication
payment_service --> stripe: Payment Processing
orchestration_agent --> vertex_ai: AI/ML Services
journey_agent --> maps_api: Location Services
recommendation_agent --> vertex_ai: ML Recommendations
search_service --> vertex_ai: Semantic Search

# Cloud Infrastructure
postgres --> gcp: Managed Database
mongodb --> gcp: Managed Database
redis --> gcp: Managed Cache
elasticsearch --> gcp: Managed Search
auth_service --> gcp: Container Runtime
user_service --> gcp: Container Runtime
activity_service --> gcp: Container Runtime
booking_service --> gcp: Container Runtime
payment_service --> gcp: Container Runtime
ai_chat_service --> gcp: Container Runtime
search_service --> gcp: Container Runtime
orchestration_agent --> gcp: AI/ML Runtime
```

## Architecture Highlights for Eraser AI

### Key System Features:
1. **Agentic AI System** - Three-tier AI architecture with orchestration
2. **Knowledge Graph** - Neo4j powering Sri Lankan tourism ontology  
3. **Microservices** - Scalable, independently deployable services
4. **Multi-Database** - PostgreSQL, Neo4j, MongoDB, Redis, Elasticsearch
5. **Cloud-Native** - Google Cloud Platform with managed services

### Color Coding Scheme:
- **Blue**: Client interfaces and databases
- **Orange**: Gateway and Firebase services  
- **Purple**: AI/ML components and orchestration
- **Green**: AI agents and knowledge systems
- **Red**: Authentication and caching
- **Cyan**: Core business services
- **Yellow**: Payment processing
- **Gray**: Search and discovery

### Icon Mapping:
- **smartphone**: Mobile app interface
- **monitor**: Web dashboard
- **gateway**: API gateway layer
- **brain**: AI orchestration
- **route**: Journey tracking
- **recommend**: Recommendation engine
- **lock**: Security services
- **user**: User management
- **star**: Activities and experiences
- **calendar**: Booking system
- **credit-card**: Payment processing
- **chat**: Conversational AI
- **search**: Search and discovery
- **database**: Data storage
- **graph**: Graph database
- **memory**: Caching layer
- **cloud**: Cloud services
- **fire**: Firebase
- **payment**: Payment gateway
- **map**: Location services

## Instructions for Eraser AI:

1. **Copy the YAML specification** above into Eraser AI
2. **Generate the diagram** using the cloud architecture template
3. **Customize colors** using the color scheme provided
4. **Adjust layout** for better readability (top-to-bottom flow)
5. **Export as SVG/PNG** for professional presentation

This will create a comprehensive, professional architecture diagram showing:
- Complete system topology
- Agentic AI innovation
- Microservices architecture  
- Database relationships
- External integrations
- Cloud infrastructure

The diagram will clearly visualize how HiddenLanka's AI-powered tourism platform scales from mobile app to intelligent recommendations using cutting-edge agentic AI technology.