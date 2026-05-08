import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv

load_dotenv()
uri = os.getenv("MONGODB_URI")
client = AsyncIOMotorClient(uri)
db = client["shopnex"]

async def main():
    users = await db.users.find({}).to_list(length=100)
    for u in users:
        print(f"Email: {u.get('email')}, Role: {u.get('role')}")
    client.close()

asyncio.run(main())
