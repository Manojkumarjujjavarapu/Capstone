"""
AI Configuration - Groq LLM + ChromaDB + Sentence Transformers
"""
import os
from openai import AzureOpenAI
import chromadb
from chromadb.utils import embedding_functions
from config import settings

# AI Client
ai_client = None

# ChromaDB
chroma_client = None
product_collection = None
knowledge_collection = None

# Embedding function
embedding_fn = None

def init_ai():
    """Initialize all AI services"""
    global ai_client, chroma_client, product_collection, knowledge_collection, embedding_fn
    
    # Init Azure OpenAI
    ai_client = AzureOpenAI(
        api_key=settings.AZURE_OPENAI_API_KEY,
        api_version=settings.AZURE_OPENAI_API_VERSION,
        azure_endpoint=settings.AZURE_OPENAI_ENDPOINT
    )
    
    # Init embedding function (runs locally, no API key needed)
    embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name="all-MiniLM-L6-v2"
    )
    
    # Init ChromaDB (persistent local storage)
    chroma_client = chromadb.PersistentClient(path=settings.CHROMADB_PATH)
    
    # Create/get collections
    product_collection = chroma_client.get_or_create_collection(
        name="products",
        embedding_function=embedding_fn,
        metadata={"description": "ShopNex product catalog for RAG"}
    )
    
    knowledge_collection = chroma_client.get_or_create_collection(
        name="knowledge_base",
        embedding_function=embedding_fn,
        metadata={"description": "ShopNex company knowledge base"}
    )
    
    # Seed knowledge base with company info
    _seed_knowledge_base()
    
    print("✅ AI Services initialized (Azure OpenAI + ChromaDB + Embeddings)")

def _seed_knowledge_base():
    """Seed the knowledge base with ShopNex company information"""
    existing = knowledge_collection.count()
    if existing > 0:
        return
    
    knowledge_docs = [
        "ShopNex is a luxury e-commerce platform specializing in premium, high-end products including designer fashion, luxury electronics, fine home decor, and exclusive accessories.",
        "ShopNex offers free shipping on all orders over $500. Standard shipping takes 3-5 business days. Express shipping (1-2 days) is available for an additional $25.",
        "ShopNex has a 30-day return policy for all products in original condition. Luxury items must be returned with all original packaging and authentication cards.",
        "ShopNex accepts all major credit cards, PayPal, and offers installment payments through Afterpay for orders over $200.",
        "ShopNex customer support is available Monday through Saturday, 9 AM to 8 PM IST. For urgent issues, customers can connect with a live agent through the chatbot.",
        "ShopNex guarantees authenticity on all products. Every luxury item comes with a certificate of authenticity and is sourced directly from authorized dealers.",
        "ShopNex loyalty program: Earn 1 point per $1 spent. 500 points = $25 discount. Gold members (10,000+ points) get early access to new arrivals and exclusive discounts.",
        "ShopNex gift wrapping is available for $15. Premium gift boxes with personalized messages are available for $35.",
        "For sellers: ShopNex charges a 12% commission on each sale. Seller payouts are processed weekly via bank transfer. Sellers must maintain a minimum 4.0 rating.",
        "ShopNex partners with DHL, FedEx, and Blue Dart for shipping. International shipping is available to 50+ countries with customs handled by ShopNex."
    ]
    
    knowledge_collection.add(
        documents=knowledge_docs,
        ids=[f"kb_{i}" for i in range(len(knowledge_docs))]
    )
    print(f"✅ Seeded {len(knowledge_docs)} knowledge base entries")

def get_ai_client():
    global ai_client
    if ai_client is None:
        try:
            ai_client = AzureOpenAI(
                api_key=settings.AZURE_OPENAI_API_KEY,
                api_version=settings.AZURE_OPENAI_API_VERSION,
                azure_endpoint=settings.AZURE_OPENAI_ENDPOINT
            )
        except Exception as e:
            print(f"Failed to initialize Azure OpenAI client: {e}. Please check your API key.")
    return ai_client

def get_product_collection():
    return product_collection

def get_knowledge_collection():
    return knowledge_collection

def get_embedding_fn():
    return embedding_fn
