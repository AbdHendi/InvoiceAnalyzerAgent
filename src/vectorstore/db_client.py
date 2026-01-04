from weaviate.classes.query import Filter
from dataclasses import dataclass
import logging
from typing import List, Optional, Union, Dict, Any
import asyncio
from weaviate import use_async_with_local
from weaviate.classes.init import Auth
from typing import Type, TypeVar
import os
import yaml

from src.vectorstore.collections import setup_insurance_collections

logger = logging.getLogger(__name__)



T = TypeVar('T', bound='WeaviateDBConfig')
@dataclass
class WeaviateDBConfig:
    db_url: str = "weaviate"
    port: int = 8080
    grpc_port: int = 50051
    max_workers: int = 4


    @classmethod
    def from_yaml(cls: Type[T], file_path: str) -> T:
        with open(file_path, "r") as f:
            data = yaml.safe_load(f)
        return cls(**data)

class AsyncWeaviateDB:
    """Async production-ready RAG system using Weaviate for streaming ingestion"""

    _db_instance: Optional['AsyncWeaviateDB'] = None
    _lock = asyncio.Lock()
    _initialized = False

    def __new__(cls, *args, **kwargs):
        raise TypeError(
            "AsyncWeaviateDB cannot be instantiated directly. "
            "Use 'await AsyncWeaviateDB.get_instance()' instead."
        )

    @classmethod
    async def get_instance(cls, config: Union[WeaviateDBConfig, None] = None) -> 'AsyncWeaviateDB':
        """Get or create the singleton instance (thread-safe)"""
        async with cls._lock:
            if cls._db_instance is None:
                # Bypass __new__ restriction
                instance = object.__new__(cls)
                instance._init(config)
                await instance.connect()
                await setup_insurance_collections(instance.client)
                logger.info("Collections ready")
                cls._db_instance = instance
            return cls._db_instance


    def _init(self, config: Union[WeaviateDBConfig, None]):
        """Internal initialization (called only once)"""
        if self._initialized:
            return

        self.connected = False
        if config is None:
            config = WeaviateDBConfig()
        self.config = config
        self.db_url = config.db_url
        self.max_workers = config.max_workers
        self.client = None
        self._initialized = True

    @classmethod
    def reset_instance(cls):
        """Reset singleton (useful for testing)"""
        cls._db_instance = None
        cls._initialized = False


    async def __aenter__(self):
        """Async context manager entry"""
        await self.connect()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        await self.close()


    async def is_live(self):
        self.connected =  await self.client.is_live()
        return self.connected

    async def connect(self):
        """Initialize connection to Weaviate"""

        if self.client:
            is_live = await self.client.is_live()
            if is_live:
                return

        try:
            # For containerized deployments, ensure proper host resolution
            host = self.db_url.replace("http://", "").replace("https://", "")

            self.client = use_async_with_local(
                host=host,
                port=self.config.port,
                grpc_port=self.config.grpc_port,
                headers={
                    "X-OpenAI-Api-Key": os.getenv("OPENAI_API_KEY"),
                    "X-HuggingFace-Api-Key": os.getenv("HUGGINGFACE_API_KEY"),
                },
                auth_credentials=Auth.api_key(api_key=os.getenv("WEAVIATE_API_KEY"))
            )

        except Exception as e:
            logger.error(f"Failed to connect to Weaviate: {e}")
            raise
        await self.client.connect()
        logger.info("Connected to Weaviate successfully")
    
    async def check_health(self) -> dict:
        """
        Check the health status of Weaviate instance.
        
        Returns:
            Dictionary with health status information
        """
        try:

            is_ready = await self.client.is_ready()
            is_live = await self.client.is_live()
            
            return {
                "ready": is_ready,
                "live": is_live,
                "status": "healthy" if (is_ready and is_live) else "unhealthy"
            }
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return {
                "ready": False,
                "live": False,
                "status": "unhealthy",
                "error": str(e)
            }

    async def close(self):
        """Close connections and cleanup"""
        if self.client:
            await self.client.close()
        AsyncWeaviateDB._db_instance = None
        logger.info("Closed Weaviate connections")
    
    async def list_collections(self) -> list:
        """
        List all collections in the Weaviate instance.
        
        Returns:
            List of collection names
        """
        try:

            collections = await self.client.collections.list_all()
            return [col for col in collections.keys()]
        except Exception as e:
            logger.error(f"Failed to list collections: {e}")
            return []
    
    async def delete_collection(self, collection_name: str) -> bool:
        """
        Delete a collection from Weaviate.
        
        Args:
            collection_name: Name of the collection to delete
        
        Returns:
            True if deletion was successful, False otherwise
        """
        try:

            await self.client.collections.delete(collection_name)
            logger.info(f"Collection '{collection_name}' deleted successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to delete collection '{collection_name}': {e}")
            return False
    
    async def collection_exists(self, collection_name: str) -> bool:
        """
        Check if a collection exists.
        
        Args:
            collection_name: Name of the collection to check
        
        Returns:
            True if collection exists, False otherwise
        """
        try:

            return await self.client.collections.exists(collection_name)
        except Exception as e:
            logger.error(f"Failed to check collection existence: {e}")
            return False
    
    async def get_collection_stats(self, collection_name: str) -> dict:
        """
        Get statistics for a collection.
        
        Args:
            collection_name: Name of the collection
        
        Returns:
            Dictionary with collection statistics
        """
        try:

            collection = self.client.collections.get(collection_name)
            
            # Get object count using aggregate
            response = await collection.aggregate.over_all(total_count=True)
            
            return {
                "name": collection_name,
                "object_count": response.total_count if response else 0,
                "exists": True
            }
        except Exception as e:
            logger.error(f"Failed to get collection stats for '{collection_name}': {e}")
            return {
                "name": collection_name,
                "object_count": 0,
                "exists": False,
                "error": str(e)
            }


    def _filter_none_values(self, data):
        """
        Recursively remove None values from a dictionary or list.
        
        Args:
            data: Dictionary or list that may contain None values
        
        Returns:
            Cleaned data with None values removed
        """
        if isinstance(data, dict):
            return {
                k: self._filter_none_values(v)
                for k, v in data.items()
                if v is not None
            }
        elif isinstance(data, list):
            return [self._filter_none_values(item) for item in data if item is not None]
        else:
            return data
    
    async def insert_invoice(self, invoice: dict) -> str:
        """
        Insert an invoice chunk into the Invoices collection.
        
        Args:
            invoice: Dictionary with invoice properties
        
        Returns:
            UUID of the inserted invoice
        """
        try:
            clean_data = self._filter_none_values(invoice)

            collection = self.client.collections.get("Invoices")
            
            uuid = await collection.data.insert(properties=clean_data)
            return str(uuid)
        except Exception as e:
            logger.error(f"Error inserting document chunk: {e}")
            raise

    async def insert_invoices(self, invoices: List[dict]) -> List[str]:
        coroutines = [self.insert_invoice(invoice=invoice) for invoice in invoices]

        ids = await asyncio.gather(*coroutines)

        return ids
    

    
    async def search_invoices(
        self,
        query: str,
        limit: int = 5,
        date: str = None,
        invoice_id: str = None,
        page_number: str = None,
        total_amount: float = None,
        unit_price: float = None,
        quantity: int = None
    ) -> list:
        """
        Search Invoices using semantic search with optional filters.
        
        Args:
            query: Search query text
            limit: Maximum number of results
            date: Filter by date
            invoice_id: Filter by invoice_id
            page_number: Filter by page_number
            total_amount: Filter by page_number
            unit_price: Filter by unit_price
            quantity: Filter by quantity

        Returns:
            List of matching document chunks with metadata
        """
        try:
            if not query or not query.strip():
                return []
            

            

            collection = self.client.collections.get("Invoices")

            # Build filters
            where_conditions = []
            if date:
                where_conditions.append(Filter.by_property("delivery_date").equal(date))
            if invoice_id:
                where_conditions.append(Filter.by_property("invoice_id").equal(invoice_id))
            if page_number:
                where_conditions.append(Filter.by_property("page_number").equal(page_number))

            if total_amount:
                where_conditions.append(Filter.by_property("total_amount").equal(total_amount))
            if unit_price:
                where_conditions.append(Filter.by_property("unit_price").equal(unit_price))
            if quantity:
                where_conditions.append(Filter.by_property("quantity").equal(quantity))
            
            # Combine filters
            where_filter = None
            if where_conditions:
                where_filter = where_conditions[0]
                for condition in where_conditions[1:]:
                    where_filter = where_filter & condition
            
            # Search
            response = await collection.query.near_text(
                query=query,
                limit=limit,
                filters=where_filter,
                return_metadata=["score", "distance"]
            )
            
            # Format results
            results = []
            for obj in response.objects:
                result = {**obj.properties}
                results.append(result)
            return results
            
        except Exception as e:
            logger.error(f"Error searching Invoices: {e}")
            return []

    async def get_all_invoices(
            self,
            limit: int = 10,
            offset: int = 0,
            return_properties: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        try:
            collection = self.client.collections.use("Invoices")
            response = await collection.query.fetch_objects(
                limit=limit,
                offset=offset,
                return_properties=return_properties,
            )
            invoices = [obj.properties for obj in response.objects]
            return {
                "invoices": invoices,
                "count": len(invoices),
                "limit": limit,
                "offset": offset,
            }
        except Exception as e:
            logger.error(f"Error retrieving all invoices: {e}")
            return {"invoices": [], "count": 0, "limit": limit, "offset": offset}
    




