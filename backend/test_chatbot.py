import asyncio
from services.chatbot_service import generate_response
from database import connect_to_mongo, close_mongo_connection
from services.ai_config import init_ai

async def test():
    await connect_to_mongo()
    init_ai()
    try:
        res = await generate_response(None, "give me the best dress for summer", "customer", [])
        print("Success:", res)
    except Exception as e:
        import traceback
        traceback.print_exc()
    await close_mongo_connection()

if __name__ == "__main__":
    asyncio.run(test())
