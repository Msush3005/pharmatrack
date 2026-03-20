from fastapi import APIRouter
from pydantic import BaseModel
from typing import List
from app.api.search import search_chunks_endpoint, SearchRequest
from app.services.generator import generate_answer

router = APIRouter()

class AnswerRequest(BaseModel):
    query: str
    k: int = 8

class AnswerResponse(BaseModel):
    answer: str
    sources: List[str]

@router.post("/answer", response_model=AnswerResponse)
def answer_endpoint(req: AnswerRequest):
    search_req = SearchRequest(query=req.query, k=req.k)
    chunks = search_chunks_endpoint(search_req)
    
    if not chunks:
        return AnswerResponse(answer="I cannot answer this based on the retrieved documents.", sources=[])
        
    context = "\n\n".join([f"Chunk ID: {c.chunk_id}\nContent: {c.text}" for c in chunks])
    sources = list(set([c.document_id for c in chunks]))
    
    answer_text = generate_answer(req.query, context)
    
    return AnswerResponse(answer=answer_text, sources=sources)
