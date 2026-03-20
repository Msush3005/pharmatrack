from fastapi import APIRouter, UploadFile, File, HTTPException
import uuid, os
from app.db.sqlite_client import get_conn
from app.ingest.pipeline import ingest_document

router = APIRouter()

UPLOAD_DIR = "storage/uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/documents/upload")
async def upload_document(file: UploadFile = File(...), metadata: str | None = None):
    doc_id = str(uuid.uuid4())
    path = os.path.join(UPLOAD_DIR, f"{doc_id}_{file.filename}")
    with open(path, "wb") as f:
        f.write(await file.read())
    
    conn = get_conn()
    cur = conn.cursor()
    try:
        cur.execute(
            "INSERT INTO documents (document_id, filename, path, metadata, status) VALUES (?, ?, ?, ?, ?)",
            (doc_id, file.filename, path, metadata or "{}", "uploaded")
        )
        conn.commit()
    finally:
        conn.close()
        
    return {"document_id": doc_id, "filename": file.filename, "path": path}

@router.post("/documents/{doc_id}/index")
async def index_document(doc_id: str):
    conn = get_conn()
    cur = conn.cursor()
    try:
        row = cur.execute("SELECT path, status FROM documents WHERE document_id = ?", (doc_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Document not found")
        if row["status"] == "indexed":
            return {"document_id": doc_id, "message": "Already indexed"}
        
        path = row["path"]
        chunks_count = ingest_document(doc_id, path)
        
        cur.execute("UPDATE documents SET status = 'indexed' WHERE document_id = ?", (doc_id,))
        conn.commit()
        
        return {"document_id": doc_id, "status": "indexed", "chunks_indexed": chunks_count}
    finally:
        conn.close()
