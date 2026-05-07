import logging
from utils.debug_logger import debug_log
from services.role_based_router import route_with_role
from agents.data_analyst_agent import analyze_data
from agents.document_agent import process_document_query
from agents.ml_expert_agent import analyze_ml

logger = logging.getLogger("shopnex.agents.router")

async def route_query(query: str) -> str:
    """
    Determine which agent should handle the query using LLM.
    This replaces keyword heuristics to handle typos and semantic intent properly.
    """
    from services.ai_config import get_ai_client
    from config import settings
    
    prompt = f"""
Analyze the following query and determine which specialized AI agent should handle it.

Choose EXACTLY ONE of the following three options, outputting ONLY the raw string name:
- "ml_expert" (For: forecasting, future predictions, anomalies, spikes, drops, predictive modeling)
- "data_analyst" (For: historical reports, day reports, sales data, revenue, top selling products, performance)
- "document" (For: general chat, product specifications, shipping, policies, or if it doesn't clearly fit)

Query: "{query}"
"""
    try:
        client = get_ai_client()
        response = client.chat.completions.create(
            model=settings.AZURE_OPENAI_DEPLOYMENT,
            messages=[{"role": "system", "content": prompt}],
            temperature=0,
            max_completion_tokens=10
        )
        agent = response.choices[0].message.content.strip().lower()
        
        # Clean up possible punctuation
        agent = agent.replace('"', '').replace('.', '')
        
        debug_log("ROUTER", f"LLM Selected agent: {agent}")
        if agent in ["ml_expert", "data_analyst", "document"]:
            return agent
            
    except Exception as e:
        debug_log("ERROR", f"LLM routing failed: {e}")
        
    debug_log("ROUTER", "Fallback to document agent")
    return "document"

class AgentRouter:
    async def route_query_to_agent(self, query: str) -> str:
        name = await route_query(query)
        return f"{name}_agent"

    async def execute(self, agent_name: str, query: str):
        if agent_name == "data_analyst_agent":
            return await analyze_data(query)
        elif agent_name == "ml_expert_agent":
            return await analyze_ml(query)
        elif agent_name == "document_agent":
            return await process_document_query(query)
        return {"error": "Agent execution failed"}

    async def handle(self, request):
        return await route_with_role(request, base_router=self)

router_instance = AgentRouter()
