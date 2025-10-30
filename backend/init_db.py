#!/usr/bin/env python3
"""
Database initialization script for HiddenLanka FastAPI backend.
Sets up initial data and creates necessary collections/indexes.
"""
import asyncio
import os
import sys
from pathlib import Path

# Add the app directory to the Python path
sys.path.insert(0, str(Path(__file__).parent / "app"))

from app.core.config import get_settings
from app.database.connection import DatabaseManager
from app.models.user import User
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def init_postgresql():
    """Initialize PostgreSQL database with tables."""
    try:
        db_manager = DatabaseManager()
        await db_manager.init_databases()
        
        # Import SQLAlchemy models to create tables
        from sqlalchemy import create_engine
        from app.models.user import Base
        
        settings = get_settings()
        engine = create_engine(settings.database_url.replace("+asyncpg", ""))
        
        logger.info("Creating PostgreSQL tables...")
        Base.metadata.create_all(bind=engine)
        logger.info("✅ PostgreSQL tables created successfully")
        
    except Exception as e:
        logger.error(f"❌ PostgreSQL initialization failed: {e}")
        return False
    return True

async def init_mongodb():
    """Initialize MongoDB collections and indexes."""
    try:
        db_manager = DatabaseManager()
        await db_manager.init_databases()
        mongo_db = db_manager.mongodb
        
        # Create collections if they don't exist
        collections = [
            "conversations",
            "ai_feedback", 
            "search_analytics",
            "user_preferences"
        ]
        
        existing_collections = await mongo_db.list_collection_names()
        
        for collection_name in collections:
            if collection_name not in existing_collections:
                await mongo_db.create_collection(collection_name)
                logger.info(f"✅ Created MongoDB collection: {collection_name}")
        
        # Create indexes
        conversations = mongo_db.conversations
        await conversations.create_index("user_id")
        await conversations.create_index("created_at")
        await conversations.create_index([("user_id", 1), ("created_at", -1)])
        
        ai_feedback = mongo_db.ai_feedback
        await ai_feedback.create_index("conversation_id")
        await ai_feedback.create_index("user_id")
        await ai_feedback.create_index("rating")
        
        logger.info("✅ MongoDB collections and indexes created successfully")
        
    except Exception as e:
        logger.error(f"❌ MongoDB initialization failed: {e}")
        return False
    return True

async def init_neo4j():
    """Initialize Neo4j with Sri Lankan tourism knowledge graph."""
    try:
        db_manager = DatabaseManager()
        await db_manager.init_databases()
        neo4j_driver = db_manager.neo4j_driver
        
        async with neo4j_driver.session() as session:
            # Create constraints
            constraints = [
                "CREATE CONSTRAINT country_name IF NOT EXISTS FOR (c:Country) REQUIRE c.name IS UNIQUE",
                "CREATE CONSTRAINT city_name IF NOT EXISTS FOR (c:City) REQUIRE c.name IS UNIQUE",
                "CREATE CONSTRAINT activity_id IF NOT EXISTS FOR (a:Activity) REQUIRE a.id IS UNIQUE",
                "CREATE CONSTRAINT location_id IF NOT EXISTS FOR (l:Location) REQUIRE l.id IS UNIQUE"
            ]
            
            for constraint in constraints:
                try:
                    await session.run(constraint)
                except Exception as e:
                    logger.warning(f"Constraint already exists or error: {e}")
            
            # Create basic Sri Lanka data
            sri_lanka_data = """
            // Create Sri Lanka country node
            MERGE (sl:Country {
                name: 'Sri Lanka',
                code: 'LK',
                description: 'Beautiful island nation in the Indian Ocean'
            })
            
            // Create provinces
            MERGE (western:Province {name: 'Western', country: 'Sri Lanka'})
            MERGE (central:Province {name: 'Central', country: 'Sri Lanka'})
            MERGE (southern:Province {name: 'Southern', country: 'Sri Lanka'})
            MERGE (northern:Province {name: 'Northern', country: 'Sri Lanka'})
            MERGE (eastern:Province {name: 'Eastern', country: 'Sri Lanka'})
            MERGE (northwestern:Province {name: 'North Western', country: 'Sri Lanka'})
            MERGE (northcentral:Province {name: 'North Central', country: 'Sri Lanka'})
            MERGE (uva:Province {name: 'Uva', country: 'Sri Lanka'})
            MERGE (sabaragamuwa:Province {name: 'Sabaragamuwa', country: 'Sri Lanka'})
            
            // Create major cities
            MERGE (colombo:City {
                name: 'Colombo',
                province: 'Western',
                description: 'Commercial capital and largest city',
                latitude: 6.9271,
                longitude: 79.8612
            })
            MERGE (kandy:City {
                name: 'Kandy',
                province: 'Central', 
                description: 'Cultural capital and UNESCO World Heritage site',
                latitude: 7.2906,
                longitude: 80.6337
            })
            MERGE (galle:City {
                name: 'Galle',
                province: 'Southern',
                description: 'Historic fort city and UNESCO World Heritage site',
                latitude: 6.0329,
                longitude: 80.2168
            })
            MERGE (anuradhapura:City {
                name: 'Anuradhapura',
                province: 'North Central',
                description: 'Ancient capital and archaeological wonder',
                latitude: 8.3114,
                longitude: 80.4037
            })
            MERGE (polonnaruwa:City {
                name: 'Polonnaruwa',
                province: 'North Central',
                description: 'Medieval capital with ancient ruins',
                latitude: 7.9403,
                longitude: 81.0188
            })
            
            // Create relationships
            MERGE (sl)-[:HAS_PROVINCE]->(western)
            MERGE (sl)-[:HAS_PROVINCE]->(central)
            MERGE (sl)-[:HAS_PROVINCE]->(southern)
            MERGE (western)-[:HAS_CITY]->(colombo)
            MERGE (central)-[:HAS_CITY]->(kandy)
            MERGE (southern)-[:HAS_CITY]->(galle)
            
            // Create activity categories
            MERGE (cultural:ActivityCategory {
                name: 'Cultural',
                description: 'Cultural sites, temples, and heritage locations'
            })
            MERGE (nature:ActivityCategory {
                name: 'Nature',
                description: 'National parks, wildlife, and natural attractions'
            })
            MERGE (beach:ActivityCategory {
                name: 'Beach',
                description: 'Coastal activities and beach destinations'
            })
            MERGE (adventure:ActivityCategory {
                name: 'Adventure',
                description: 'Trekking, climbing, and adventure sports'
            })
            
            // Create sample activities
            MERGE (temple_tooth:Activity {
                id: 'temple-of-tooth',
                name: 'Temple of the Sacred Tooth Relic',
                description: 'Sacred Buddhist temple housing tooth relic of Buddha',
                category: 'Cultural',
                city: 'Kandy',
                rating: 4.8,
                duration_hours: 2
            })
            MERGE (sigiriya:Activity {
                id: 'sigiriya-rock',
                name: 'Sigiriya Rock Fortress',
                description: 'Ancient rock fortress and UNESCO World Heritage site',
                category: 'Cultural',
                rating: 4.9,
                duration_hours: 4
            })
            
            // Create relationships for activities
            MERGE (kandy)-[:HAS_ACTIVITY]->(temple_tooth)
            MERGE (temple_tooth)-[:BELONGS_TO]->(cultural)
            MERGE (sigiriya)-[:BELONGS_TO]->(cultural)
            """
            
            await session.run(sri_lanka_data)
            logger.info("✅ Neo4j Sri Lankan tourism knowledge graph initialized")
        
    except Exception as e:
        logger.error(f"❌ Neo4j initialization failed: {e}")
        return False
    return True

async def init_redis():
    """Initialize Redis with basic configuration."""
    try:
        db_manager = DatabaseManager()
        await db_manager.init_databases()
        redis_client = db_manager.redis
        
        # Test connection and set some initial cache data
        await redis_client.ping()
        
        # Set some initial cache keys
        await redis_client.setex("system:status", 3600, "initialized")
        await redis_client.setex("cache:version", 86400, "1.0.0")
        
        logger.info("✅ Redis initialized and tested successfully")
        
    except Exception as e:
        logger.error(f"❌ Redis initialization failed: {e}")
        return False
    return True

async def main():
    """Main initialization function."""
    logger.info("🚀 Initializing HiddenLanka databases...")
    logger.info("=" * 60)
    
    # Check environment variables
    settings = get_settings()
    if not all([
        settings.database_url,
        settings.mongodb_url, 
        settings.neo4j_url,
        settings.redis_url
    ]):
        logger.error("❌ Missing required database URLs in environment")
        logger.error("Please check your .env file configuration")
        return False
    
    results = []
    
    # Initialize databases
    logger.info("📊 Initializing PostgreSQL...")
    results.append(await init_postgresql())
    
    logger.info("📄 Initializing MongoDB...")  
    results.append(await init_mongodb())
    
    logger.info("🕸️ Initializing Neo4j...")
    results.append(await init_neo4j())
    
    logger.info("⚡ Initializing Redis...")
    results.append(await init_redis())
    
    # Summary
    logger.info("\n" + "=" * 60)
    if all(results):
        logger.info("🎉 All databases initialized successfully!")
        logger.info("✅ PostgreSQL: Ready")
        logger.info("✅ MongoDB: Ready")  
        logger.info("✅ Neo4j: Ready")
        logger.info("✅ Redis: Ready")
        logger.info("\n🚀 Backend is ready to start!")
        return True
    else:
        logger.error("❌ Some databases failed to initialize")
        for i, (db_name, result) in enumerate(zip(
            ["PostgreSQL", "MongoDB", "Neo4j", "Redis"], results
        )):
            status = "✅" if result else "❌"
            logger.error(f"{status} {db_name}: {'Ready' if result else 'Failed'}")
        return False

if __name__ == "__main__":
    try:
        success = asyncio.run(main())
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        logger.info("\n👋 Database initialization cancelled")
        sys.exit(1)
    except Exception as e:
        logger.error(f"\n❌ Unexpected error: {e}")
        sys.exit(1)