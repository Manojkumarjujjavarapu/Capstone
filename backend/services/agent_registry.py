ROLE_AGENT_MAP = {
    "seller": [
        "data_analyst_agent",
        "document_agent",
        "ml_expert_agent"
    ],
    "customer": [
        "document_agent"
    ]
}

def get_allowed_agents(role: str):
    return ROLE_AGENT_MAP.get(role, [])
