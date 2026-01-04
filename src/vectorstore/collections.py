import weaviate
from weaviate.classes.config import Configure, Property, DataType

import logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)



async def setup_insurance_collections(client: weaviate.WeaviateAsyncClient):
    

    if not await client.collections.exists("Invoices"):
        try:
            await client.collections.create(
                name="Invoices",
                description="Invoices",
                vectorizer_config=Configure.Vectorizer.text2vec_huggingface(
                    model="sentence-transformers/all-MiniLM-L6-v2",
                ),
                properties=[
                    Property(
                        name="doc_id",
                        data_type=DataType.TEXT,
                        description="Document identifier",
                        skip_vectorization=True
                    ),
                    Property(
                        name="invoice_id",
                        data_type=DataType.TEXT,
                        description="Unique identifier for current invoice",
                        skip_vectorization=True
                    ),
                    Property(
                        name="quantity",
                        data_type=DataType.INT,
                        skip_vectorization=True
                    ),
                    Property(
                        name="unit_price",
                        data_type=DataType.NUMBER,
                        description="Unique identifier for current invoice",
                        skip_vectorization=True
                    ),
                    Property(
                        name="total_amount",
                        data_type=DataType.NUMBER,
                        skip_vectorization=True
                    ),
                    Property(
                        name="delivery_date",
                        data_type=DataType.DATE,
                        skip_vectorization=True
                    ),
                    Property(
                        name="description",
                        data_type=DataType.TEXT,
                        skip_vectorization=True
                    ),
                    Property(
                        name="content",
                        data_type=DataType.TEXT,
                        description="Chunked text content from the document"
                    ),
                    Property(
                        name="page_number",
                        data_type=DataType.INT,
                        description="Page number where this chunk appears",
                        skip_vectorization=True
                    )
                ]
            )
            logger.info("Invoices collection created successfully")
        except Exception as e:
            logger.error(f"Invoices collection creation error: {e}")



    



