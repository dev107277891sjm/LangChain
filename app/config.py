"""Load settings from environment."""
import os

def load_dotenv_safe():
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass

load_dotenv_safe()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
COLLECTION_NAME = os.getenv("QDRANT_COLLECTION", "langchain_rag_docs")
