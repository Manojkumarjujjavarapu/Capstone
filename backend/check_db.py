import asyncio
from database import get_database, connect_to_mongo

async def check():
    await connect_to_mongo()
    db = get_database()
    users = await db.users.find({}).to_list(length=10)
    for u in users:
        print(u["email"], u["role"], u.get("password") is not None)

asyncio.run(check())
