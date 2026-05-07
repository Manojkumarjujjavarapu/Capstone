import asyncio
from config import settings
from motor.motor_asyncio import AsyncIOMotorClient

async def reset_db():
    print("Connecting to MongoDB...")
    client = AsyncIOMotorClient(settings.MONGODB_URI)
    db = client[settings.DATABASE_NAME]
    
    collections = ["products", "users", "cart", "orders", "chat_messages"]
    for col in collections:
        await db[col].drop()
        print(f"  ✅ Dropped '{col}' collection")
    
    print("\n✅ Database reset complete. Restart the server to re-seed data.")

if __name__ == "__main__":
    asyncio.run(reset_db())
