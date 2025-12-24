from pydantic import BaseModel
from typing import List

class DocxRequest(BaseModel):
    title: str
    content: str
    sources: List[str]


class MergeRequest(BaseModel):
    query: str
    sources_contents: List[str]
    page_word_count: int = 512


class MergeResponse(BaseModel):
    pages: List[str]
    count: int
    page_word_count: int
