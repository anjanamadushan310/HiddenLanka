# HiddenLanka FastAPI Backend 🏝️

A comprehensive FastAPI backend for the HiddenLanka tourism platform with innovative agentic AI system.

## 🚀 Features

### Core Backend
- **FastAPI** with async/await patterns
- **Multi-Database Architecture** (PostgreSQL, MongoDB, Neo4j, Redis)
- **JWT Authentication** with Firebase integration
- **RESTful APIs** with automatic OpenAPI documentation
- **Comprehensive Error Handling** and logging

### Agentic AI System 🤖
- **Orchestration Agent**: Master coordinator with intent classification
- **Journey Tracking Agent**: Specialized trip planning and progress tracking
- **Recommendation Agent**: Personalized activity and location suggestions
- **Knowledge Graph**: Neo4j-powered Sri Lankan tourism data

### Microservices
- **Authentication Service**: User registration, login, OAuth2
- **User Management**: Profile management, preferences
- **Activity Service**: Tourism activities, bookings, reviews
- **AI Chat Service**: Intelligent conversation with agentic AI
- **Search Service**: Full-text search, autocomplete, trending
- **Payment Service**: Stripe integration, secure transactions

## 🛠️ Technology Stack

### Backend Framework
- **FastAPI** 0.104.1 - Modern, fast web framework
- **Uvicorn** - ASGI server for production
- **Pydantic** - Data validation and serialization

### Databases
- **PostgreSQL** - Primary relational database
- **MongoDB** - Document storage for conversations
- **Neo4j** - Knowledge graph for tourism data
- **Redis** - Caching and session management

### AI/ML Stack
- **LangChain** - AI framework for agent orchestration
- **OpenAI GPT-4** - Primary language model
- **Google Vertex AI** - Alternative AI provider
- **Vector Embeddings** - Semantic search capabilities

### External Integrations
- **Stripe** - Payment processing
- **SendGrid** - Email notifications
- **AWS S3** - File storage
- **Google Maps API** - Location services
- **Firebase** - Authentication provider

## 📁 Project Structure

```
backend/
├── app/
│   ├── main.py                 # FastAPI application entry point
│   ├── core/
│   │   ├── config.py          # Configuration management
│   │   └── security.py        # Authentication & security
│   ├── database/
│   │   └── connection.py      # Multi-database connections
│   ├── ai/
│   │   ├── orchestration_agent.py  # Master AI coordinator
│   │   ├── journey_agent.py        # Journey tracking specialist
│   │   ├── recommendation_agent.py # Recommendation specialist
│   │   └── knowledge_graph.py      # Neo4j interface
│   ├── models/
│   │   └── user.py            # SQLAlchemy models
│   ├── schemas/
│   │   ├── user.py            # User Pydantic models
│   │   ├── activity.py        # Activity models
│   │   ├── ai_chat.py         # AI chat models
│   │   └── ...                # Other schemas
│   ├── services/
│   │   ├── user_service.py    # User business logic
│   │   └── ai_chat_service.py # AI system orchestration
│   └── api/v1/endpoints/
│       ├── auth.py            # Authentication endpoints
│       ├── users.py           # User management
│       ├── activities.py      # Tourism activities
│       ├── ai_chat.py         # AI conversation
│       ├── search.py          # Search functionality
│       └── payments.py        # Payment processing
├── requirements.txt           # Python dependencies
├── .env.example              # Environment template
├── start_server.py           # Development server script
└── README.md                # This file
```

## 🏃‍♂️ Quick Start

### Method 1: Automated Setup (Recommended)

```bash
# Navigate to backend directory
cd backend

# Run the automated setup script
python start_server.py
```

This will automatically:
- ✅ Check Python version (3.8+ required)
- 📦 Create virtual environment
- 📥 Install dependencies
- ⚙️ Setup environment file
- 🚀 Start the development server

### Method 2: Manual Setup

1. **Create Virtual Environment**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # macOS/Linux
   source venv/bin/activate
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Environment Configuration**
   ```bash
   # Windows
   copy .env.example .env
   
   # macOS/Linux
   cp .env.example .env
   ```

4. **Configure Environment Variables**
   Edit `.env` file with your settings:
   ```env
   # Database URLs
   DATABASE_URL=postgresql://user:password@localhost/hiddenlanka
   MONGODB_URL=mongodb://localhost:27017/hiddenlanka
   NEO4J_URL=bolt://localhost:7687
   REDIS_URL=redis://localhost:6379
   
   # API Keys
   OPENAI_API_KEY=your_openai_key
   GOOGLE_AI_API_KEY=your_google_ai_key
   STRIPE_SECRET_KEY=your_stripe_key
   SENDGRID_API_KEY=your_sendgrid_key
   
   # Security
   SECRET_KEY=your_secret_key_here
   JWT_SECRET_KEY=your_jwt_secret
   ```

5. **Start Development Server**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

## 🌐 API Endpoints

### Access Points
- **API Server**: http://localhost:8000
- **Interactive Docs**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc

### Main Endpoints

#### Authentication
- `POST /api/v1/auth/register` - User registration
- `POST /api/v1/auth/login` - User login
- `POST /api/v1/auth/refresh` - Token refresh
- `POST /api/v1/auth/logout` - User logout

#### AI Chat System 🤖
- `POST /api/v1/ai-chat/message` - Send message to AI system
- `GET /api/v1/ai-chat/conversations` - Get conversation history
- `POST /api/v1/ai-chat/feedback` - Provide feedback on AI responses

#### Activities & Tourism
- `GET /api/v1/activities/` - List activities
- `GET /api/v1/activities/{id}` - Get activity details
- `POST /api/v1/activities/book` - Book an activity
- `GET /api/v1/activities/bookings` - Get user bookings

#### Search & Discovery
- `GET /api/v1/search/activities` - Search activities
- `GET /api/v1/search/autocomplete` - Autocomplete suggestions
- `GET /api/v1/search/trending` - Trending searches

#### Payments
- `POST /api/v1/payments/create-payment-intent` - Create payment
- `POST /api/v1/payments/confirm-payment` - Confirm payment
- `GET /api/v1/payments/history` - Payment history

## 🤖 Agentic AI Architecture

The backend features an innovative three-tier agentic AI system:

### 1. Orchestration Agent
- **Role**: Master coordinator and decision maker
- **Capabilities**: Intent classification, agent routing, response synthesis
- **Intelligence**: Determines which specialized agents to engage

### 2. Journey Tracking Agent
- **Role**: Trip planning and progress monitoring
- **Capabilities**: Itinerary creation, booking management, real-time updates
- **Intelligence**: Contextual journey understanding and optimization

### 3. Recommendation Agent
- **Role**: Personalized content curation
- **Capabilities**: Activity suggestions, location recommendations, preference learning
- **Intelligence**: User behavior analysis and preference modeling

### Knowledge Graph Integration
- **Neo4j Database**: Stores relationships between locations, activities, and user preferences
- **Semantic Understanding**: Enables context-aware recommendations
- **Real-time Updates**: Dynamic learning from user interactions

## 🗄️ Database Setup

### PostgreSQL (Primary Database)
```sql
-- Create database
CREATE DATABASE hiddenlanka;

-- Create user
CREATE USER hiddenlanka_user WITH ENCRYPTED PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE hiddenlanka TO hiddenlanka_user;
```

### MongoDB (Conversations)
```javascript
// Create database and collections
use hiddenlanka
db.createCollection("conversations")
db.createCollection("ai_feedback")
```

### Neo4j (Knowledge Graph)
```cypher
// Create initial nodes and relationships
CREATE (sl:Country {name: 'Sri Lanka', code: 'LK'})
CREATE (colombo:City {name: 'Colombo', province: 'Western'})
CREATE (kandy:City {name: 'Kandy', province: 'Central'})
```

### Redis (Caching)
```bash
# Start Redis server
redis-server

# Test connection
redis-cli ping
```

## 🧪 Testing

### Run Tests
```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run all tests
pytest

# Run with coverage
pytest --cov=app tests/
```

### Test Structure
```
tests/
├── test_auth.py           # Authentication tests
├── test_ai_agents.py      # AI system tests
├── test_activities.py     # Activity service tests
└── conftest.py           # Test configuration
```

## 🚀 Deployment

### Production Environment Variables
```env
ENVIRONMENT=production
DEBUG=False
DATABASE_URL=postgresql://prod_user:prod_pass@db_host/prod_db
MONGODB_URL=mongodb://prod_host:27017/prod_db
REDIS_URL=redis://prod_host:6379
```

### Docker Deployment
```dockerfile
# Dockerfile example
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Required | Default |
|----------|-------------|----------|---------|
| `DATABASE_URL` | PostgreSQL connection string | Yes | - |
| `MONGODB_URL` | MongoDB connection string | Yes | - |
| `NEO4J_URL` | Neo4j connection string | Yes | - |
| `REDIS_URL` | Redis connection string | Yes | - |
| `OPENAI_API_KEY` | OpenAI API key | Yes | - |
| `SECRET_KEY` | Application secret key | Yes | - |
| `JWT_SECRET_KEY` | JWT signing key | Yes | - |
| `ENVIRONMENT` | Environment (dev/prod) | No | development |
| `DEBUG` | Debug mode | No | True |

## 📊 Monitoring & Logging

### Structured Logging
- **Format**: JSON structured logs
- **Levels**: DEBUG, INFO, WARNING, ERROR, CRITICAL
- **Components**: Request ID tracking, user context, performance metrics

### Health Checks
- `GET /health` - Basic health check
- `GET /health/detailed` - Detailed system status
- **Monitoring**: Database connections, AI service status, cache health

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 API Documentation

### Swagger/OpenAPI
- **Interactive Docs**: http://localhost:8000/docs
- **JSON Schema**: http://localhost:8000/openapi.json

### Authentication
All protected endpoints require JWT token in header:
```
Authorization: Bearer <jwt_token>
```

### Response Format
```json
{
  "success": true,
  "data": {
    // Response data
  },
  "message": "Success message",
  "timestamp": "2024-01-01T00:00:00Z"
}
```

### Error Format
```json
{
  "success": false,
  "error": {
    "code": "ERROR_CODE",
    "message": "Error description",
    "details": {}
  },
  "timestamp": "2024-01-01T00:00:00Z"
}
```

## 🔒 Security

- **JWT Authentication** with secure token rotation
- **Password Hashing** using bcrypt
- **CORS Protection** with configurable origins
- **Rate Limiting** on all endpoints
- **Input Validation** with Pydantic schemas
- **SQL Injection Protection** through SQLAlchemy ORM

## 📞 Support

For questions, issues, or contributions:

- **Email**: support@hiddenlanka.com
- **Documentation**: [API Docs](http://localhost:8000/docs)
- **Issues**: GitHub Issues page

---

## 🎯 Architecture Highlights

### Scalable Design
- **Microservices Architecture**: Loosely coupled, independently deployable
- **Async/Await**: Non-blocking I/O for high concurrency
- **Database Sharding**: Multi-database strategy for optimal performance

### AI Innovation
- **Multi-Agent System**: Specialized AI agents for different domains
- **Knowledge Graph**: Neo4j for complex relationship modeling
- **Contextual Intelligence**: Conversation memory and user preference learning

### Production Ready
- **Comprehensive Testing**: Unit, integration, and E2E tests
- **Monitoring & Logging**: Structured logging with request tracing
- **Security First**: Industry-standard authentication and authorization
- **Documentation**: Complete API documentation with examples

---

**Built with ❤️ for Sri Lankan Tourism** 🏝️