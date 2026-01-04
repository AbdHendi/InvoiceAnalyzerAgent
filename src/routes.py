import time

from fastapi import APIRouter, HTTPException, BackgroundTasks, Query
from pydantic import BaseModel, Field
from typing import Optional, List
import logging
from src.vectorstore.db_client import AsyncWeaviateDB
from fastapi import status
from fastapi.responses import JSONResponse

from src.agents import answer_question, APIAnswerResponse
from src.ingestion_pipeline import run_ingestion_pipeline

logger = logging.getLogger(__name__)

router = APIRouter()



class QueryRequest(BaseModel):
    """Request model for Q&A endpoint."""
    query: str = Field(..., min_length=1, description="User question in English or Arabic")


class IngestionRequest(BaseModel):
    """Request model for ingestion endpoint."""
    data_dir: Optional[str] = Field(
        None, 
        description="Path to data directory"
    )


class IngestionResponse(BaseModel):
    status: str
    message: str
    stats: Optional[dict] = None





@router.post("/answer", response_model=APIAnswerResponse)
async def query_endpoint(request: QueryRequest):
    try:
        logger.info(f"Received query: {request.query[:100]}...")
        
        response: APIAnswerResponse = await answer_question(
            query=request.query,
        )
        
        return response
        
    except Exception as e:
        logger.error(f"Error processing query: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process query: {str(e)}"
        )


@router.post("/ingest", response_model=IngestionResponse)
async def ingest_endpoint(
    request: IngestionRequest,
    background_tasks: BackgroundTasks
):
    try:
        logger.info("Starting ingestion pipeline...")
        
        background_tasks.add_task(
            run_ingestion_pipeline,
            data_dir=request.data_dir
        )
        
        return IngestionResponse(
            status="started",
            message="Ingestion pipeline started in background. Check logs for progress.",
            stats=None
        )
        
    except Exception as e:
        logger.error(f"Error starting ingestion: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to start ingestion: {str(e)}"
        )


@router.get(
    "/invoices",
    summary="Get all invoices with pagination",
)
async def get_all_invoices(
        limit: int = Query(default=10, ge=1, le=100, description="Number of invoices per page"),
        offset: int = Query(default=0, ge=0, description="Number of invoices to skip")
):
    """
    Retrieve all invoices with pagination.
    """
    db = await AsyncWeaviateDB.get_instance()
    result = await db.get_all_invoices(
        limit=limit,
        offset=offset
    )
    return result





@router.get("/health", status_code=status.HTTP_200_OK)
def health_check():
    return JSONResponse(content={"status": "healthy", "timestamp": time.time()})