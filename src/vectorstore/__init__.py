"""
Vectorstore module for managing Weaviate collections and database connections.
"""

from .db_client import AsyncWeaviateDB
from .collections import setup_insurance_collections

__all__ = [
    "AsyncWeaviateDB",
    "setup_insurance_collections",
]

