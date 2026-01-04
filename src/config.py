import os
from dotenv import load_dotenv
from openai import AsyncOpenAI
from src.vectorstore import AsyncWeaviateDB
import instructor
from instructor import AsyncInstructor


# Load environment variables
load_dotenv(override=True)


def singleton(cls):
    instances = {}

    def get_instance(*args, **kwargs):
        if cls not in instances:
            instances[cls] = cls(*args, **kwargs)
        return instances[cls]
    
    return get_instance
    

@singleton
class Config:
    """Base configuration class with common settings."""

    # Model Provider Settings
    MODEL_PROVIDER = os.getenv('MODEL_PROVIDER') 
    
    # OpenAI Settings
    OPENAI_MODEL_NAME = os.getenv('OPENAI_MODEL_NAME', 'gpt-4o')
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')

    
    # Weaviate Configuration
    WEAVIATE_HOST = os.getenv("WEAVIATE_HOST", "localhost")
    WEAVIATE_PORT = int(os.getenv("WEAVIATE_PORT", 8080))
    WEAVIATE_GRPC_PORT = int(os.getenv("WEAVIATE_GRPC_PORT", 50051))
    WEAVIATE_API_KEY = os.getenv("WEAVIATE_API_KEY")
    
    # Embedding Model Settings
    EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")

    # FastAPI Settings
    DEBUG = False
    TESTING = False
    
    # Server Settings
    HOST = os.getenv('HOST', '0.0.0.0')
    PORT = int(os.getenv('PORT', 5000))


def get_config():   
    config = Config()
    return config


@singleton
class ClientManager:
    """Manages external service clients (OpenAI, Weaviate)."""
    
    def __init__(self, config: Config = None):
        self.config = config or get_config()
        self._openai_client = None


    @property
    def openai_client(self) -> AsyncInstructor:
        """Get or create OpenAI client."""
        if self._openai_client is None:
            self._openai_client = instructor.from_openai(AsyncOpenAI(api_key=self.config.OPENAI_API_KEY))
        return self._openai_client






def get_clients() -> ClientManager:
    """Get the global client manager instance."""
    return ClientManager() 