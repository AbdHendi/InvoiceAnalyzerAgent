
from typing import List, Optional
from pydantic import BaseModel, Field


class Citation(BaseModel):
    doc_id: str = Field(description="Document identifier")
    invoice_id: Optional[str] = Field(default=None, description="Invoice ID")
    content_snippet: str = Field(description="Relevant excerpt from source")


class LLMAnswerResponse(BaseModel):
    answer: str = Field(description="Concise response in the query language")
    citation: Citation = Field(default=None, description="Source citation")
    confidence: Optional[float] = Field(default=None, ge=0, le=1, description="Confidence score 0-1")

class APIAnswerResponse(BaseModel):
    answer: str = Field(description="Concise response in the query language")
    citation: Citation = Field(default=None, description="Source citation")
    confidence: Optional[float] = Field(default=None, ge=0, le=1, description="Confidence score 0-1")
    latency_ms: float = 0
    estimated_tokens: int = 0

class InvoiceModel(BaseModel):
    invoice_id: str
    description: str
    delivery_date: str
    unit_price: float
    total_amount: float
    quantity: int
    valid: bool
