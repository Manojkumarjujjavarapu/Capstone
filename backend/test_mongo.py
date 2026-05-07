import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
import sys
import certifi

async def main():
    try:
        uri = "mongodb+srv://jujjavarapumanojkumar666999_db_user:nansYd-menzig-tysna1@cluster0.yeuahin.mongodb.net/?appName=Cluster0&tlsAllowInvalidCertificates=true"
        client = AsyncIOMotorClient(uri, serverSelectionTimeoutMS=5000, tlsCAFile=certifi.where())
        await client.admin.command('ping')
        print("Connected to MongoDB!")
    except Exception as e:
        print(f"Failed to connect: {e}")

asyncio.run(main())
