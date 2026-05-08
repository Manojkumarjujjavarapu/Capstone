import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv
from passlib.context import CryptContext

load_dotenv()
uri = os.getenv("MONGODB_URI")
client = AsyncIOMotorClient(uri)
db = client["shopnex"]
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

async def main():
    user = await db.users.find_one({"email": "john@example.com"})
    print("User found:", user is not None)
    if user:
        print("Hash:", user.get("password"))
        try:
            is_valid = pwd_context.verify("customer123", user.get("password"))
            print("Password valid:", is_valid)
        except Exception as e:
            print("Error verifying:", e)
    client.close()

asyncio.run(main())
