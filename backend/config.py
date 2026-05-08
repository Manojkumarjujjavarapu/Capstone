import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    APP_NAME: str = "ShopNex - AI E-Commerce Platform"
    APP_VERSION: str = "2.0.0"
    
    # MongoDB
    MONGODB_URI: str = os.getenv("MONGODB_URI", "mongodb://localhost:27017").strip()
    DATABASE_NAME: str = os.getenv("DATABASE_NAME", "shopnex").strip()
    
    # JWT
    JWT_SECRET: str = os.getenv("JWT_SECRET", "shopnex-super-secret-key-change-in-production-2024").strip()
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_HOURS: int = 72
    
    # Server
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    
    # Upload
    UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", "uploads")
    MAX_FILE_SIZE: int = 5 * 1024 * 1024  # 5MB
    
    # AI - Groq & ElevenLabs (Legacy/Fallback)
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    GROQ_MODEL: str = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
    ELEVENLABS_API_KEY: str = os.getenv("ELEVENLABS_API_KEY", "")
    
    # AI - Azure OpenAI
    USE_AZURE_OPENAI: bool = os.getenv("USE_AZURE_OPENAI", "true").lower() == "true"
    AZURE_OPENAI_API_KEY: str = os.getenv("AZURE_OPENAI_API_KEY", "").strip()
    _raw_endpoint = os.getenv("AZURE_OPENAI_ENDPOINT", "https://shopnex-rg.cognitiveservices.azure.com/").strip()
    AZURE_OPENAI_ENDPOINT: str = _raw_endpoint.split("/openai/")[0] if "/openai/" in _raw_endpoint else _raw_endpoint
    AZURE_OPENAI_API_VERSION: str = os.getenv("AZURE_OPENAI_API_VERSION", "2025-04-01-preview")
    AZURE_OPENAI_DEPLOYMENT: str = os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-5.4-mini")
    
    # Vector Database - ChromaDB
    CHROMADB_PATH: str = os.getenv("CHROMADB_PATH", "./chromadb_data")

    # Debugging
    DEBUG_MODE: bool = False

settings = Settings()
