from services.agent_registry import get_allowed_agents

async def route_with_role(request, base_router):

    role = request.role
    query = request.query

    allowed_agents = get_allowed_agents(role)

    # SELLER LOGIC
    if role == "seller":
        agent = await base_router.route_query_to_agent(query)

        if agent in allowed_agents:
            return await base_router.execute(agent, query), agent

        return {"error": "Agent not allowed"}, "none"

    # CUSTOMER LOGIC
    if role == "customer":
        # Always route to document agent for customers
        return await base_router.execute("document_agent", query), "document_agent"

    return {"error": "Invalid role"}, "none"
