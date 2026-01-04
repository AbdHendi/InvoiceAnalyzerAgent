from typing import List, Dict, Any
from langchain_core.tools import tool
import logging

from src.vectorstore.db_client import AsyncWeaviateDB

logger = logging.getLogger(__name__)



@tool
async def search_invoices_tool(
        query: str,
        limit: int = 5,
        date: str = None,
        invoice_id: str = None,
        page_number: str = None,
        total_amount: float = None,
        unit_price: float = None,
        quantity: int = None
) -> List[Dict[str, Any]]:
    """
    Use this tool to search invoice documents using semantic understanding with optional structured filters.
    It is the primary way to retrieve relevant invoice line items, pages, or sections before answering user questions.

    Capabilities

    * Performs semantic (meaning-based) search, not just keyword matching
    * Supports filtering by:
        - Invoice date
        - Invoice ID
        - Page number
        - Total amount
        - Unit price
        - Quantity

    Returns the most relevant invoice chunks with metadata for citation
    
    Args:
        query: Search query describing what you're looking for
        limit: Maximum number of results (default 5)
        date: Filter by date
        invoice_id: Filter by invoice_id
        page_number: Filter by page_number
        total_amount: Filter by page_number
        unit_price: Filter by unit_price
        quantity: Filter by quantity
    
    Returns:
        List of document chunks with content and metadata
    """
    try:
        client = await AsyncWeaviateDB.get_instance()

        results = await client.search_invoices(
            query=query,
            limit=limit,
            date=date,
            page_number=page_number,
            invoice_id=invoice_id,
            total_amount=total_amount,
            unit_price=unit_price,
            quantity=quantity,
        )
        
        logger.info(f"Found {len(results)} invoices for query: {query[:50]}")
        return results
        
    except Exception as e:
        logger.error(f"Error searching documents: {e}")
        return []




