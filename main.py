import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src.routes import router
from src.config import get_config
import uvicorn

from src.vectorstore.db_client import AsyncWeaviateDB

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("="*60)
    logger.info("STARTING INVOICE AGENT API")
    logger.info("="*60)
    
    try:
        config = get_config()
        logger.info(f"Loaded configuration")
        logger.info(f"Weaviate: {config.WEAVIATE_HOST}:{config.WEAVIATE_PORT}")
        logger.info(f"Model: {config.OPENAI_MODEL_NAME}")


        client = await AsyncWeaviateDB.get_instance()

        logger.info("Connected to Weaviate")
        
        # Get collection stats
        for collection_name in ["Invoices"]:
            stats = await client.get_collection_stats(collection_name)
            logger.info(f"  {collection_name}: {stats['object_count']} objects")

        
        logger.info("="*60)
        logger.info("API READY")
        logger.info("="*60)
        
    except Exception as e:
        logger.error(f"Startup failed: {e}")

    yield
    
    # Shutdown
    logger.info("Shutting down API...")
    try:

        db = await AsyncWeaviateDB.get_instance()
        if db is not None:
            logger.info("Closing Weaviate database connections...")

            # Close the database connection
            await db.close()
        logger.info("Disconnected from Weaviate")
    except Exception as e:
        logger.error(f"Shutdown error: {e}")

app = FastAPI(
    title="Invoice RAG App",
    description="Question answering API for insurance support using RAG",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "detail": str(exc)
        }
    )



app.include_router(router, prefix="/api/v1", tags=["Q&A"])


@app.get("/")
async def root():
    return {
        "service": "Invoices RAG App",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "query": "/api/v1/answer",
            "ingest": "/api/v1/ingest",
            "docs": "/docs"
        }
    }


if __name__ == "__main__":

    
    config = get_config()
    
    uvicorn.run(
        "main:app",
        host=config.HOST,
        port=config.PORT,
        reload=True,
        log_level="info"
    )

