# HiddenLanka Backend Development Guide 🚀

This guide will help you set up and start developing with the HiddenLanka FastAPI backend.

## 📋 Prerequisites

### Required Software
- **Python 3.8+** (recommended: Python 3.11)
- **Git** for version control
- **Docker & Docker Compose** (optional, for databases)

### Required Services (choose one option)

#### Option 1: Local Installation
- **PostgreSQL** (primary database)
- **MongoDB** (document storage)  
- **Neo4j** (knowledge graph)
- **Redis** (caching)

#### Option 2: Docker Compose (Recommended)
All databases can be run via Docker Compose (see Database Setup below).

## 🚀 Quick Setup (5 minutes)

### 1. Automated Setup (Recommended)
```bash
# Navigate to backend directory
cd mobile-expo-workspace/backend

# Run automated setup
python start_server.py
```

The script will:
- ✅ Check Python version
- 📦 Create virtual environment
- 📥 Install all dependencies
- ⚙️ Create environment configuration
- 🗄️ Initialize databases (optional)
- 🚀 Start development server

### 2. Manual Setup (If you prefer control)

#### Step 1: Virtual Environment
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

#### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

#### Step 3: Environment Configuration
```bash
# Copy environment template
copy .env.example .env  # Windows
cp .env.example .env    # macOS/Linux

# Edit .env with your settings (see Configuration section)
```

#### Step 4: Database Setup (see next section)

#### Step 5: Start Development Server
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 🗄️ Database Setup

### Option A: Docker Compose (Easiest)
```bash
# Start all databases
docker-compose up -d

# Check status
docker-compose ps

# Initialize with sample data
python init_db.py
```

This starts:
- PostgreSQL on port 5432
- MongoDB on port 27017  
- Neo4j on ports 7474 (HTTP) and 7687 (Bolt)
- Redis on port 6379

### Option B: Local Installation

#### PostgreSQL Setup
```bash
# Install PostgreSQL (varies by OS)
# Create database and user
createdb hiddenlanka
createuser -P hiddenlanka_user  # Set password: hiddenlanka_password
```

#### MongoDB Setup
```bash
# Install MongoDB
# Start MongoDB service
# Create database (handled automatically by app)
```

#### Neo4j Setup
```bash
# Install Neo4j Community Edition
# Set password: hiddenlanka_password
# Start Neo4j service
```

#### Redis Setup
```bash
# Install Redis
# Start Redis service
```

## ⚙️ Configuration

Edit your `.env` file with the following settings:

### Database URLs
```env
# PostgreSQL
DATABASE_URL=postgresql+asyncpg://hiddenlanka_user:hiddenlanka_password@localhost:5432/hiddenlanka

# MongoDB  
MONGODB_URL=mongodb://localhost:27017/hiddenlanka
# Or with authentication:
# MONGODB_URL=mongodb://admin:hiddenlanka_password@localhost:27017/hiddenlanka?authSource=admin

# Neo4j
NEO4J_URL=bolt://neo4j:hiddenlanka_password@localhost:7687

# Redis
REDIS_URL=redis://localhost:6379
# Or with password:
# REDIS_URL=redis://:hiddenlanka_password@localhost:6379
```

### API Keys (Required for AI Features)
```env
# OpenAI (primary AI provider)
OPENAI_API_KEY=sk-your-openai-api-key-here

# Google AI (alternative provider)
GOOGLE_AI_API_KEY=your-google-ai-api-key

# Stripe (for payments)
STRIPE_SECRET_KEY=sk_test_your-stripe-secret-key
STRIPE_PUBLISHABLE_KEY=pk_test_your-stripe-publishable-key

# SendGrid (for emails)
SENDGRID_API_KEY=SG.your-sendgrid-api-key

# AWS S3 (for file storage)
AWS_ACCESS_KEY_ID=your-aws-access-key
AWS_SECRET_ACCESS_KEY=your-aws-secret-key
AWS_S3_BUCKET=your-s3-bucket-name

# Firebase (for authentication)
FIREBASE_PROJECT_ID=your-firebase-project-id
FIREBASE_PRIVATE_KEY=your-firebase-private-key
FIREBASE_CLIENT_EMAIL=your-firebase-client-email
```

### Security Settings
```env
# Generate secure random keys
SECRET_KEY=your-super-secret-key-here-at-least-32-characters-long
JWT_SECRET_KEY=another-super-secret-jwt-key-here-different-from-above
JWT_EXPIRE_MINUTES=60

# Environment
ENVIRONMENT=development
DEBUG=True

# CORS (for frontend)
ALLOWED_ORIGINS=["http://localhost:3000", "http://localhost:19006"]
```

## 🧪 Testing Your Setup

### Run Backend Tests
```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run comprehensive backend tests
python test_backend.py

# Or run specific test suites
pytest tests/ -v
```

### Manual API Testing
1. Start the backend: `python start_server.py`
2. Open API docs: http://localhost:8000/docs
3. Test endpoints using the interactive documentation

### Health Checks
- Basic health: http://localhost:8000/health
- Detailed status: http://localhost:8000/health/detailed
- API schema: http://localhost:8000/openapi.json

## 🏗️ Development Workflow

### 1. Start Development Session
```bash
# Activate virtual environment
venv\Scripts\activate  # Windows
source venv/bin/activate  # macOS/Linux

# Start databases (if using Docker)
docker-compose up -d

# Start backend with auto-reload
uvicorn app.main:app --reload --port 8000
```

### 2. Code Structure
```
app/
├── main.py              # FastAPI app entry point
├── core/                # Core configuration
├── api/v1/endpoints/    # API route handlers
├── services/            # Business logic
├── models/              # Database models
├── schemas/             # Pydantic models
├── ai/                  # Agentic AI system
└── database/            # Database connections
```

### 3. Adding New Features

#### New API Endpoint
1. Create schema in `app/schemas/`
2. Add business logic in `app/services/`
3. Create endpoint in `app/api/v1/endpoints/`
4. Register route in `app/api/v1/api.py`

#### New Database Model
1. Create model in `app/models/`
2. Update database connection if needed
3. Create/update schemas in `app/schemas/`

#### New AI Agent Feature
1. Extend agents in `app/ai/`
2. Update orchestration logic
3. Add new intents if needed

### 4. Code Quality
```bash
# Format code
black app/
isort app/

# Type checking
mypy app/

# Run tests
pytest tests/ -v

# Test coverage
pytest --cov=app tests/
```

## 🤖 AI System Development

The backend features a sophisticated agentic AI system:

### Architecture
- **Orchestration Agent**: Routes requests to appropriate specialists
- **Journey Agent**: Handles trip planning and tracking
- **Recommendation Agent**: Provides personalized suggestions

### Adding New AI Capabilities
1. **Extend Agent**: Add methods to existing agents
2. **New Intent**: Add new intent classification in orchestration agent
3. **Knowledge Graph**: Update Neo4j relationships for better recommendations

### AI Configuration
```env
# Primary AI provider
OPENAI_API_KEY=your-key
OPENAI_MODEL=gpt-4

# Alternative provider
GOOGLE_AI_API_KEY=your-key
GOOGLE_AI_MODEL=gemini-pro

# Agent settings
AI_TEMPERATURE=0.7
AI_MAX_TOKENS=2000
AI_TIMEOUT_SECONDS=30
```

## 🐛 Debugging

### Common Issues

#### Database Connection Errors
```bash
# Check database status
docker-compose ps

# Check database logs
docker-compose logs postgres
docker-compose logs mongodb
docker-compose logs neo4j
docker-compose logs redis

# Restart databases
docker-compose restart
```

#### Import Errors
```bash
# Ensure virtual environment is activated
which python  # Should point to venv

# Reinstall dependencies
pip install -r requirements.txt
```

#### Port Already in Use
```bash
# Check what's using port 8000
netstat -ano | findstr :8000  # Windows
lsof -i :8000                 # macOS/Linux

# Use different port
uvicorn app.main:app --port 8001
```

### Debug Mode
```bash
# Run with debug logging
export LOG_LEVEL=DEBUG  # macOS/Linux
set LOG_LEVEL=DEBUG     # Windows
uvicorn app.main:app --reload --log-level debug
```

### API Debugging
- Use interactive docs: http://localhost:8000/docs
- Check logs in terminal where uvicorn is running
- Use browser dev tools for network inspection

## 📝 Useful Commands

### Database Management
```bash
# Initialize databases with sample data
python init_db.py

# Reset databases (Docker)
docker-compose down -v
docker-compose up -d

# Database backups
docker-compose exec postgres pg_dump -U hiddenlanka_user hiddenlanka > backup.sql
docker-compose exec mongodb mongodump --db hiddenlanka --out /backup/
```

### Development Server
```bash
# Standard development server
uvicorn app.main:app --reload

# With specific host and port
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Production-like (no reload)
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### Testing
```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_auth.py -v

# Run with coverage
pytest --cov=app --cov-report=html

# Backend integration tests
python test_backend.py --url http://localhost:8000
```

## 🚀 Production Deployment

### Environment Setup
```env
ENVIRONMENT=production
DEBUG=False
DATABASE_URL=postgresql+asyncpg://user:pass@prod-host:5432/db
# ... other production settings
```

### Docker Deployment
```bash
# Build production image
docker build -t hiddenlanka-backend .

# Run production container
docker run -d \
  -p 8000:8000 \
  --env-file .env.production \
  hiddenlanka-backend
```

### Performance Optimization
- Use PostgreSQL connection pooling
- Configure Redis caching properly
- Set up proper logging and monitoring
- Use ASGI server like Gunicorn + Uvicorn workers

## 📚 Additional Resources

### Documentation
- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [SQLAlchemy Docs](https://docs.sqlalchemy.org/)
- [LangChain Docs](https://python.langchain.com/)
- [Neo4j Developer Docs](https://neo4j.com/developer/)

### API Documentation
- Interactive Docs: http://localhost:8000/docs
- Alternative Docs: http://localhost:8000/redoc
- OpenAPI Schema: http://localhost:8000/openapi.json

### Monitoring
- Health Check: http://localhost:8000/health
- Detailed Status: http://localhost:8000/health/detailed

---

Happy coding! 🎉 If you encounter any issues, check the logs first, then refer to this guide or the main README.md file.