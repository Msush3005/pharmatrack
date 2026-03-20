from fastapi import APIRouter
from pydantic import BaseModel
from typing import List
from app.services.embeddings import embed_texts
from app.services.faiss_store import search_vector
from app.db.sqlite_client import get_conn
from app.config import settings

router = APIRouter()

class SearchRequest(BaseModel):
    query: str
    k: int = settings.top_k

class ChunkResult(BaseModel):
    chunk_id: str
    document_id: str
    text: str
    score: float

@router.post("/search", response_model=List[ChunkResult])
def search_chunks_endpoint(req: SearchRequest):
    query_emb = embed_texts([req.query])[0]
    distances, indices = search_vector(query_emb.reshape(1, -1), k=req.k)
    
    if not distances or not indices:
        return []

    dist_list = distances[0]
    idx_list = indices[0]
    
    results = []
    conn = get_conn()
    cur = conn.cursor()
    try:
        for d, i in zip(dist_list, idx_list):
            if i == -1 or d < settings.similarity_threshold:
                continue
            
            row = cur.execute("SELECT chunk_id, document_id, text FROM chunks WHERE embedding_index = ?", (int(i),)).fetchone()
            if row:
                results.append(ChunkResult(
                    chunk_id=row["chunk_id"],
                    document_id=row["document_id"],
                    text=row["text"],
                    score=float(d)
                ))
    finally:
        conn.close()
        
    return results
