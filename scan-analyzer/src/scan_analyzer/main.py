from typing import List, Optional
from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from file_loaders import load_file, Document
from pydantic import BaseModel, Field
from ocr import run_ocr
import tempfile
from rag import VectorDBManager, RAGAgent, ConversationManager
from searchers.keyword_search import ExactSearcher, SemanticSearcher
import os
from pathlib import Path

app = FastAPI(title="Scan Analyzer API", version="0.0.1")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allows_credentials=True,
    allows_methods=["*"],
    allow_headers=["*"],
)

# Managers

db_manager= VectorDBManager(db_path="./vector_db")
rag_agent = RAGAgent(db_manager, api_key=os.getenv("GOOGLE_API_KEY"))
conversation_managers = {}

# Models for requests and responses

class DocumentUploadResponse(BaseModel):
    document_id: str
    file_name: str
    page_count: int
    status: str

class OCRRequest(BaseModel):
    document_id: str
    language: str = "eng"

class OCRResponce(BaseModel):
    document_id: str
    pages_processed: int
    status: str

class SearchRequest(BaseModel):
    query: str
    text: str
    case_sensitive: Optional[bool] = True

class SemanticSearchRequest(BaseModel):
    query: str
    text: str
    language: str = "eng"
    window_buffer_size: int = 0
    threshold: float = 0.7

class TextMatch(BaseModel):
    start: int
    end: int
    search_phrase: str
    match_phrase: str

class AddToCollectionRequest(BaseModel):
    document_ids: List[str]
    collection_id: str

class RAGQueryRequest(BaseModel):
    query: str
    collection_id: str
    session_id: Optional[str] = "default"

class RAGQueryResponse(BaseModel):
    answer: str
    session_id: str

uploaded_documents = {}


@app.get("/")
def read_root():
    return {"message": "Scan Analyzer API", "version": "0.0.1"}


# endpoints for file loading

@app.post("/api/documents/upload", response_model=DocumentUploadResponse)
async def upload_document(file: UploadFile = File(...)):
    """Upload image or PDF file for processing"""
    try:
        suffix = Path(file.filename).suffix
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp_file:
            content = await file.read()
            tmp_file.write(content)
            tmp_path = tmp_file.name
        document = load_file(tmp_path)

        uploaded_documents[document.id] = document

        os.unlink(tmp_path)
        return DocumentUploadResponse(
            document_id=document.id,
            file_name=file.filename,
            page_count=document.page_num,
            status="uploaded"
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to upload document: {str(e)}")


@app.get("/api/documents/{document_id}")
def get_document_info(document_id: str):
    """Get info about uploaded content"""
    if document_id not in uploaded_documents:
        raise HTTPException(status_code=404, detail="Document not found")
    doc = uploaded_documents[document_id]
    return {
        "document_id": doc.id,
        "file_path": doc.file_path,
        "page_count": doc.page_num,
        "pages": [
            {
                "page_idx": page.page_idx,
                "has_text": page.text is not None,
                "text_length": len(page.text) if page.text else 0
            }
            for page in doc.pages
        ]
    }


@app.get("/api/documents")
def list_documents():
    """List all uploaded documents"""
    return {
        "documents": [
            {
                "document_id": doc.id,
                "file_path": doc.file_path,
                "page_count": doc.page_num
            }
            for doc in uploaded_documents.values()
        ]
    }
