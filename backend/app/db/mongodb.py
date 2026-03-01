from motor.motor_asyncio import AsyncIOMotorClient
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

class MongoDB:
    client: AsyncIOMotorClient = None
    db = None

mongodb = MongoDB()

async def connect_to_mongo():
    """Connect to MongoDB"""
    try:
        mongodb.client = AsyncIOMotorClient(
            settings.MONGODB_URL,
            maxPoolSize=10,
            minPoolSize=1
        )
        mongodb.db = mongodb.client[settings.MONGODB_DB_NAME]
        
        # Test connection
        await mongodb.client.admin.command('ping')
        logger.info("✅ Connected to MongoDB")
        
        # Create indexes
        await create_indexes()
        
    except Exception as e:
        logger.error(f"❌ Failed to connect to MongoDB: {e}")
        raise

async def close_mongo_connection():
    """Close MongoDB connection"""
    if mongodb.client:
        mongodb.client.close()
        logger.info("Disconnected from MongoDB")

async def create_indexes():
    """Create indexes for collections"""
    db = mongodb.db
    
    # Users collection indexes
    await db.users.create_index("email", unique=True)
    await db.users.create_index("username", unique=True)
    
    # Student profiles indexes
    await db.student_profiles.create_index("user_id", unique=True)
    await db.student_profiles.create_index("branch")
    await db.student_profiles.create_index("year")
    await db.student_profiles.create_index("placement_status")
    
    # Opportunities indexes
    await db.opportunities.create_index("company")
    await db.opportunities.create_index("role")
    await db.opportunities.create_index([("type", 1), ("is_active", 1)])
    
    # Applications indexes
    await db.applications.create_index([("student_id", 1), ("opportunity_id", 1)], unique=True)
    
    # Archive indexes
    await db.placement_archive.create_index("company")
    await db.placement_archive.create_index("year")
    await db.placement_archive.create_index("student_branch")
    
    logger.info("✅ Database indexes created")

def get_db():
    """Dependency to get database"""
    return mongodb.db