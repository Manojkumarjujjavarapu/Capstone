import asyncio
from database import get_database, connect_to_mongo
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

async def check():
    await connect_to_mongo()
    db = get_database()
    user = await db.users.find_one({"email": "seller@hermes.com"})
    print("User found:", user is not None)
    if user:
        is_valid = pwd_context.verify("hermes123", user["password"])
        print("Password valid:", is_valid)
        print("Stored hash:", user["password"])
        
        # Test generation and verification locally
        new_hash = pwd_context.hash("hermes123")
        print("New hash generated:", new_hash)
        print("New hash verifies:", pwd_context.verify("hermes123", new_hash))

asyncio.run(check())
