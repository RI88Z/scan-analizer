from typing import List, Optional
from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from file_loaders import load_file, Document
from pydantic import BaseModel, Field
from ocr import run_ocr
from rag import VectorDBManager, RAGAgent, ConversationManager
from searchers.keyword_search import ExactSearcher, SemanticSearcher
import os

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


@app.get("/")
def read_root():
    return {"message": "Hello World"}