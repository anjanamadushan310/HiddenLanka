"""
Database connection and session management.
"""
import asyncio
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import declarative_base
from motor.motor_asyncio import AsyncIOMotorClient
from neo4j import AsyncGraphDatabase
import redis.asyncio as aioredis
from app.core.config import settings

# SQLAlchemy (PostgreSQL)
engine = create_async_engine(
    settings.SQLALCHEMY_DATABASE_URI,
    echo=settings.DEBUG,
    future=True,
)

AsyncSessionLocal = async_sessionmaker(
    engine, 
    class_=AsyncSession, 
    expire_on_commit=False
)

Base = declarative_base()


async def get_postgres_session() -> AsyncGenerator[AsyncSession, None]:
    """Get PostgreSQL database session."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


# MongoDB
class MongoDBClient:
    client: AsyncIOMotorClient = None
    database = None


mongodb_client = MongoDBClient()


async def connect_to_mongo():
    """Create database connection to MongoDB."""
    mongodb_client.client = AsyncIOMotorClient(settings.MONGODB_URI)
    mongodb_client.database = mongodb_client.client[settings.MONGODB_DATABASE]


async def close_mongo_connection():
    """Close database connection to MongoDB."""
    if mongodb_client.client:
        mongodb_client.client.close()


async def get_mongo_database():
    """Get MongoDB database instance."""
    return mongodb_client.database


# Neo4j
class Neo4jClient:
    driver = None


neo4j_client = Neo4jClient()


async def connect_to_neo4j():
    """Create database connection to Neo4j."""
    neo4j_client.driver = AsyncGraphDatabase.driver(
        settings.NEO4J_URI,
        auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD)
    )


async def close_neo4j_connection():
    """Close database connection to Neo4j."""
    if neo4j_client.driver:
        await neo4j_client.driver.close()


async def get_neo4j_session():
    """Get Neo4j database session."""
    return neo4j_client.driver.session()


# Redis
class RedisClient:
    redis_client = None


redis_client = RedisClient()


async def connect_to_redis():
    """Create connection to Redis."""
    redis_client.redis_client = aioredis.from_url(settings.REDIS_URI)


async def close_redis_connection():
    """Close connection to Redis."""
    if redis_client.redis_client:
        await redis_client.redis_client.close()


async def get_redis_client():
    """Get Redis client instance."""
    return redis_client.redis_client


# Database initialization
async def init_databases():
    """Initialize all database connections."""
    await connect_to_mongo()
    await connect_to_neo4j()
    await connect_to_redis()


async def close_databases():
    """Close all database connections."""
    await close_mongo_connection()
    await close_neo4j_connection()
    await close_redis_connection()