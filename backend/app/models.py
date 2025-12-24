from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any


class SearchRequest(BaseModel):
    """Request model for search endpoint"""
    query: str = Field(..., description="Search query in Arabic or English")
    top_k: int = Field(default=10, ge=5, le=50, description="Number of results to retrieve")


class Source(BaseModel):
    """Model for a single retrieved source/chunk"""
    content: str = Field(..., description="The text content of the chunk")
    book_name: str = Field(..., description="Name of the source book")
    chunk_index: int = Field(..., description="Index of this chunk in the book")
    file_name: str = Field(..., description="Original Arrow file name")
    original_text: Optional[str] = Field(None, description="Original text before cleaning")
    type: str = Field(default="book", description="Source type: 'book' or 'hadith'")
    hadith_info: Optional[Dict[str, Any]] = Field(None, description="Metadata for Hadiths")


class SearchResponse(BaseModel):
    """Response model for search endpoint"""
    answer: str = Field(..., description="Generated answer from the LLM")
    retrieved_chunks: List[str] = Field(..., description="List of retrieved text chunks")
    sources: List[Source] = Field(..., description="Detailed source information for each chunk")
    query: str = Field(..., description="The original query")
    top_k: int = Field(..., description="Number of results requested")


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    message: str
    collection_count: Optional[int] = None

class ChatRequest(BaseModel):
    message: str
    history: List[Dict[str, str]] = Field(default_factory=list)

class ChatResponse(BaseModel):
    response: str
