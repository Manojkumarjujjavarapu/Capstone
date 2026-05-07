from config import settings
from services.ai_config import get_ai_client
import asyncio

async def test():
    client = get_ai_client()
    try:
        response = client.chat.completions.create(
            model=settings.AZURE_OPENAI_DEPLOYMENT,
            messages=[{"role": "user", "content": "Explain retail demand forecasting briefly"}],
            max_completion_tokens=50
        )
        print("Success:", response.choices[0].message.content)
    except Exception as e:
        print("Error:", str(e))

asyncio.run(test())
