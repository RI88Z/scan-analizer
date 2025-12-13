from typing import List, Optional
from fastapi import FastAPI, File, UploadFile, HTTPException, Form, Request, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from .file_loaders import load_file, Document
from pydantic import BaseModel, Field
from .ocr import run_ocr
import tempfile
from .rag import VectorDBManager, RAGAgent, ConversationManager
from .searchers.keyword_search import ExactSearcher, SemanticSearcher
from .config import (
    TRANSLATION_LANGUAGE_MAP,
    get_all_languages,
    is_valid_language_code,
    get_available_language_codes,
    get_default_language_code,
    is_valid_target_language,
)
from .translators import get_translator
import os
from pathlib import Path

@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.exact_searcher = ExactSearcher()
    app.state.semantic_searchers = {}
    yield


app = FastAPI(title="Scan Analyzer API", version="0.0.1", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Managers

db_manager = VectorDBManager(db_path="./vector_db", chunk_size=1024, chunk_overlap=128)
rag_agent = RAGAgent(db_manager, model="gemini-2.5-flash", api_key=os.getenv("GOOGLE_API_KEY"))
conversation_managers = {}

# Models for requests and responses


class DocumentUploadResponse(BaseModel):
    document_id: str
    file_name: str
    page_count: int
    language: str
    status: str


class OCRResponse(BaseModel):
    document_id: str
    pages_processed: int
    status: str
    language: str


class SearchRequest(BaseModel):
    query: str
    text: str
    case_sensitive: Optional[bool] = True


class SemanticSearchRequest(BaseModel):
    query: str
    text: str
    language: str = "en"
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
    session_id: str = "default"


class RAGQueryResponse(BaseModel):
    answer: str
    session_id: str


class UpdatePageTextRequest(BaseModel):
    text: str


class TextTranslationRequest(BaseModel):
    text: str
    target_language: str
    source_language: Optional[str] = None
    provider: str = "google"


# Session-based nested data structures
uploaded_documents = {}  # session_id -> {document_id -> Document}

# ============================================
# FastAPI Dependencies for Session Management
# ============================================

def validate_session_id(session_id: str) -> str:
    """Validate and sanitize session_id"""
    if not session_id or session_id.strip() == "":
        raise HTTPException(status_code=400, detail="session_id is required")

    # Prevent path traversal and injection attacks
    if "/" in session_id or "\\" in session_id or ".." in session_id:
        raise HTTPException(status_code=400, detail="Invalid session_id format")

    # Limit length to prevent abuse
    if len(session_id) > 100:
        raise HTTPException(status_code=400, detail="session_id too long")

    return session_id.strip()

def get_session_id(x_session_id: str = Header(..., description="Session ID for user isolation")) -> str:
    """Extract and validate session_id from HTTP header"""
    return validate_session_id(x_session_id)

def get_document_from_session(document_id: str, session_id: str) -> Document:
    """Get document and verify session ownership"""
    if session_id not in uploaded_documents:
        raise HTTPException(status_code=404, detail="No documents found for this session")

    if document_id not in uploaded_documents[session_id]:
        raise HTTPException(status_code=404, detail="Document not found")

    return uploaded_documents[session_id][document_id]


@app.get("/")
def read_root():
    return {"message": "Scan Analyzer API", "version": "0.0.1"}


# endpoints for file loading


@app.get("/api/documents/languages")
def get_available_languages():
    """Get list of available OCR languages"""
    return {"languages": get_all_languages()}


@app.post("/api/documents/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    language: str = Form("en"),
    session_id: str = Depends(get_session_id)
):
    """Upload image or PDF file for processing and add to session collection"""
    try:
        suffix = Path(file.filename).suffix
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp_file:
            content = await file.read()
            tmp_file.write(content)
            tmp_path = tmp_file.name
        document = load_file(tmp_path)

        if not is_valid_language_code(language):
            # Use default document language if passed is wrong
            language = get_default_language_code(language)
        document.language = language

        if session_id not in uploaded_documents:
            uploaded_documents[session_id] = {}

        uploaded_documents[session_id][document.id] = document

        db_manager.add_documents([document], session_id)

        os.unlink(tmp_path)
        return DocumentUploadResponse(
            document_id=document.id,
            file_name=file.filename,
            page_count=document.page_num,
            language=document.language,
            status="uploaded",
        )
    except Exception as e:
        raise HTTPException(
            status_code=400, detail=f"Failed to upload document: {str(e)}"
        )


@app.delete("/api/documents/{document_id}")
def delete_document(
    document_id: str,
    session_id: str = Depends(get_session_id)
):
    """Delete document form the session"""
    if session_id not in uploaded_documents:
        raise HTTPException(status_code=404, detail="Session not found")

    if document_id not in uploaded_documents[session_id]:
        raise HTTPException(status_code=404, detail="Document not found in session")

    del uploaded_documents[session_id][document_id]

    try:
        db_manager.remove_document(document_id, session_id)
    except Exception:
        ...

    return {"status": "deleted", "document_id": document_id}

@app.get("/api/documents/{document_id}")
def get_document_info(
    document_id: str,
    session_id: str = Depends(get_session_id)
):
    """Get info about uploaded content"""
    doc = get_document_from_session(document_id, session_id)

    return {
        "document_id": doc.id,
        "file_path": doc.file_path,
        "page_count": doc.page_num,
        "language": doc.language,
        "ocr_read": doc.ocr_language_used is None,
        "ocr_language_used": doc.ocr_language_used,
        "pages": [
            {
                "page_idx": page.page_idx,
                "has_text": page.text is not None,
                "text_length": len(page.text) if page.text else 0,
            }
            for page in doc.pages
        ],
    }


@app.get("/api/documents")
def list_documents(session_id: str = Depends(get_session_id)):
    """List documents for a specific session"""
    session_docs = uploaded_documents.get(session_id, {})

    return {
        "documents": [
            {
                "document_id": doc.id,
                "file_path": doc.file_path,
                "page_count": doc.page_num,
                "language": doc.language,
                "ocr_read": doc.ocr_language_used is None,
                "ocr_language_used": doc.ocr_language_used,
            }
            for doc in session_docs.values()
        ]
    }


@app.get("/api/documents/{document_id}/text")
def get_document_text(
    document_id: str,
    session_id: str = Depends(get_session_id),
    page_idx: Optional[int] = None
):
    """Get text from a document"""
    document = get_document_from_session(document_id, session_id)

    if page_idx is not None:
        if page_idx >= len(document.pages):
            raise HTTPException(status_code=404, detail="Page not found")
        return {"page_idx": page_idx, "text": document.pages[page_idx].text}

    full_text = "\n\n".join(page.text if page.text else "" for page in document.pages)

    return {
        "document_id": document.id,
        "text": full_text,
        "pages": [
            {"page_idx": page.page_idx, "text": page.text} for page in document.pages
        ],
    }


@app.post("/api/documents/{document_id}/page/{page_idx}/text")
def update_page_text(
    document_id: str,
    page_idx: int,
    request: UpdatePageTextRequest,
    session_id: str = Depends(get_session_id)
):
    """Update text for a specific page and sync to session collection"""
    document = get_document_from_session(document_id, session_id)

    if page_idx >= len(document.pages) or page_idx < 0:
        raise HTTPException(status_code=404, detail="Page not found")

    page = document.pages[page_idx]
    page.text = request.text

    try:
        db_manager.update_page(
            document_id=document.id,
            page=page,
            collection_id=session_id
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update page: {str(e)}")

    return {
        "document_id": document.id,
        "page_idx": page_idx,
        "status": "updated"
    }


@app.post("/api/documents/{document_id}/language/{language_code}")
def set_document_language(
    document_id: str,
    language_code: str,
    session_id: str = Depends(get_session_id)
):
    """Set documents language"""
    document = get_document_from_session(document_id, session_id)

    if not is_valid_language_code(language_code):
        raise HTTPException(status_code=400, detail=f"Invalid language code. Available codes: {', '.join(get_available_language_codes())}")

    document.language = language_code

    return {
        "document_id": document.id,
        "status": "updated"
    }


@app.post("/api/documents/{document_id}/ocr", response_model=OCRResponse)
def process_ocr(
    document_id: str,
    session_id: str = Depends(get_session_id)
):
    """Run OCR on document"""
    try:
        document = get_document_from_session(document_id, session_id)
        processed_document = run_ocr(document)

        db_manager.update_document(
            document=processed_document,
            collection_id=session_id
        )

        return OCRResponse(
            document_id=document.id,
            pages_processed=document.page_num,
            language=document.language,
            status="completed",
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"OCR processing failed: {str(e)}")


# search endpoints


@app.post("/api/search/exact", response_model=List[TextMatch])
def exact_search(body: SearchRequest, request: Request):
    """Perform exact text search"""
    try:
        matches = request.app.state.exact_searcher.search(
            body.query,
            body.text,
            case_sensitive=body.case_sensitive
        )
        return [
            TextMatch(
                start=match.start,
                end=match.end,
                search_phrase=match.search_phrase,
                match_phrase=match.match_phrase,
            )
            for match in matches
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")


@app.post("/api/search/semantic", response_model=List[TextMatch])
def semantic_search(body: SemanticSearchRequest, request: Request):
    """Perform semantic text search."""
    try:
        searcher = request.app.state.semantic_searchers.get(body.language)
        if searcher is None:
            searcher = SemanticSearcher(body.language)
            request.app.state.semantic_searchers[body.language] = searcher

        matches = searcher.search(
            body.query,
            body.text,
            window_buffer_size=body.window_buffer_size,
            threshold=body.threshold
        )
        return [
            TextMatch(
                start=match.start,
                end=match.end,
                search_phrase=match.search_phrase,
                match_phrase=match.match_phrase,
            )
            for match in matches
        ]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Semantic search failed: {str(e)}")


# rag endpoints


@app.post("/api/rag/collections/create")
def create_collection(collection_id: str = Form(...)):
    """Create a new RAG collection."""
    try:
        if db_manager.collection_exists(collection_id):
            raise HTTPException(status_code=400, detail="Collection already exists")

        # Create empty collection
        db_manager.client.create_collection(collection_id)
        return {"collection_id": collection_id, "status": "created"}
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to create collection: {str(e)}"
        )


@app.post("/api/rag/query", response_model=RAGQueryResponse)
def query_rag(request: RAGQueryRequest, session_id: str = Depends(get_session_id)):
    """Query documents in the session's collection."""
    try:
        # Check if session collection exists (collection_id = session_id)
        if not db_manager.collection_exists(session_id):
            raise HTTPException(
                status_code=404,
                detail=f"No documents found for session '{request.session_id}'. Upload documents with session_id parameter first."
            )

        # Get or create conversation manager for this session
        if request.session_id not in conversation_managers:
            conversation_managers[request.session_id] = ConversationManager(rag_agent)

        manager = conversation_managers[request.session_id]
        answer = manager.add_user_message(request.query, session_id)

        return RAGQueryResponse(answer=answer, session_id=request.session_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"RAG query failed: {str(e)}")


@app.get("/api/rag/conversation/{session_id}")
def get_conversation_history(session_id: str):
    """Get conversation history for a session."""
    if session_id not in conversation_managers:
        raise HTTPException(status_code=404, detail="Session not found")

    manager = conversation_managers[session_id]
    history = manager.get_history()

    return {
        "session_id": session_id,
        "messages": [
            {
                "role": msg.role.value,
                "text": msg.text,
                "documents_ids": msg.documents_ids,
            }
            for msg in history
        ],
    }


@app.delete("/api/rag/conversation/{session_id}")
def clear_conversation(session_id: str):
    """Clear conversation history for a session."""
    if session_id in conversation_managers:
        conversation_managers[session_id].clear_history()
        return {"session_id": session_id, "status": "cleared"}
    raise HTTPException(status_code=404, detail="Session not found")


# translator endpoint


@app.post("/api/tools/translate-text")
def translate_raw_text(request: TextTranslationRequest):
    """
    Translates any given text fragment without modifying the document.
    Useful for frontend 'highlight and translate' features.
    """
    if not request.text.strip():
        return {"translated_text": ""}

    if not is_valid_target_language(request.target_language):
        raise HTTPException(
            status_code=400,
            detail=f"Invalid target language. Supported: {list(TRANSLATION_LANGUAGE_MAP.keys())}",
        )

    try:
        translator = get_translator(request.provider)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    try:
        translated_text = translator.translate_text(
            text=request.text,
            target_lang=request.target_language,
            source_lang=request.source_language,
        )

        return {
            "original_text": request.text,
            "translated_text": translated_text,
            "source_language": request.source_language or "auto",
            "target_language": request.target_language,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Translation failed: {str(e)}")
