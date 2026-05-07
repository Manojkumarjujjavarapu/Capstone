from fastapi import APIRouter
import logging
import time

from models.api_models import AgentQueryRequest
from agents.agent_router import router_instance
from utils.debug_logger import debug_log

router = APIRouter(prefix="/api/agent", tags=["Agent System"])
logger = logging.getLogger("shopnex.agent.orchestrator")

@router.post("/query")
async def process_agent_query(request: AgentQueryRequest):
    """
    Orchestrator: Routes a user query to the specialized AI agent
    and returns a standardized response.
    """
    start_time = time.time()
    query = request.query
    
    logger.info(f"Orchestrator received query: '{query}'")
    
    try:
        # Delegate routing and execution to the role-based AgentRouter
        agent_response, full_agent_name = await router_instance.handle(request)
        logger.info(f"Routed to: {full_agent_name}")
            
        execution_time = (time.time() - start_time) * 1000
        
        # Enhanced Logging
        logger.info(f"Query: '{query}' | Agent: {full_agent_name} | ExecTime: {execution_time:.2f}ms")
        
        role = getattr(request, 'role', 'unknown')
        debug_log("API", f"User role: {role}")
        debug_log("API", f"Agent used: {full_agent_name}")
        
        # 3. Standardize Response
        return {
            "agent_used": full_agent_name,
            "status": "success",
            "response": agent_response,
            "execution_time_ms": round(execution_time, 2)
        }
        
    except Exception as e:
        debug_log("ERROR", str(e))
        logger.error(f"Agent Orchestration Error: {e}")
        return {
            "status": "error",
            "message": str(e)
        }

@router.get("/agents/list")
async def list_agents(role: str):
    from services.agent_registry import get_allowed_agents
    return {
        "role": role,
        "agents": get_allowed_agents(role)
    }
