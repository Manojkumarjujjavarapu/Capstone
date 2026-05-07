import logging
from services.chatbot_service import generate_response

logger = logging.getLogger("shopnex.agents.document")

async def process_document_query(query: str) -> str:
    """
    Document Agent: Uses the existing RAG pipeline in chatbot_service
    to answer customer queries based on ChromaDB context.
    """
    logger.info(f"Document Agent processing query: '{query}'")
    try:
        # Call the existing RAG pipeline
        result = await generate_response(user_id="guest", message=query, role="customer")
        return result["response"]
    except Exception as e:
        logger.error(f"Error in Document Agent: {e}")
        return "I apologize, but I am currently having trouble accessing the knowledge base."
