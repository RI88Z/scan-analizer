import os
import tempfile
from contextlib import asynccontextmanager
from pathlib import Path
from typing import List, Optional

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from .config import (
    TRANSLATION_LANGUAGE_MAP,
    get_all_languages,
    get_available_language_codes,
    get_default_language_code,
    is_valid_language_code,
    is_valid_target_language,
)
from .file_loaders import load_file
from .ocr import run_ocr
from .rag import ConversationManager, RAGAgent, VectorDBManager
from .searchers.keyword_search import ExactSearcher, SemanticSearcher
from .translators import get_translator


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

db_manager = VectorDBManager(db_path="./vector_db")
rag_agent = RAGAgent(db_manager, api_key=os.getenv("GOOGLE_API_KEY"))
conversation_managers = {}

# Models for requests and responses


class DocumentUploadResponse(BaseModel):
    document_id: str
    file_name: str
    page_count: int
    language: str
    status: str


class OCRRequest(BaseModel):
    document_id: str
    language: str = "en"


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
    collection_id: str
    session_id: Optional[str] = "default"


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


uploaded_documents = {}


@app.get("/")
def read_root():
    return {"message": "Scan Analyzer API", "version": "0.0.1"}


# endpoints for file loading


@app.get("/api/documents/languages")
def get_available_languages():
    """Get list of available OCR languages"""
    return {"languages": get_all_languages()}


@app.post("/api/documents/upload", response_model=DocumentUploadResponse)
async def upload_document(file: UploadFile = File(...), language: str = "en"):
    """Upload image or PDF file for processing"""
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

        uploaded_documents[document.id] = document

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
def list_documents():
    """List all uploaded documents"""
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
            for doc in uploaded_documents.values()
        ]
    }


@app.get("/api/documents/{document_id}/text")
def get_document_text(document_id: str, page_idx: Optional[int] = None):
    """Get text from a document"""
    if document_id not in uploaded_documents:
        raise HTTPException(status_code=404, detail="Document not found")
    document = uploaded_documents[document_id]

    if page_idx is not None:
        if page_idx >= len(document.pages):
            raise HTTPException(status_code=404, detail="Page not found")
        return {"page_idx": page_idx, "text": document.pages[page_idx].text}

    full_text = "\n\n".join(page.text if page.text else "" for page in document.pages)

    return {
        "document_id": document_id,
        "text": full_text,
        "pages": [
            {"page_idx": page.page_idx, "text": page.text} for page in document.pages
        ],
    }


@app.put("/api/documents/{document_id}/page/{page_idx}/text")
def update_page_text(document_id: str, page_idx: int, request: UpdatePageTextRequest):
    """Update text for a specific page"""
    if document_id not in uploaded_documents:
        raise HTTPException(status_code=404, detail="Document not found")

    document = uploaded_documents[document_id]

    if page_idx >= len(document.pages) or page_idx < 0:
        raise HTTPException(status_code=404, detail="Page not found")

    document.pages[page_idx].text = request.text

    return {"document_id": document_id, "page_idx": page_idx, "status": "updated"}


@app.put("/api/documents/{document_id}/language/{language_code}")
def set_document_language(document_id: str, language_code: str):
    """Set documents language"""
    if document_id not in uploaded_documents:
        raise HTTPException(status_code=404, detail="Document not found")

    if not is_valid_language_code(language_code):
        raise HTTPException(
            status_code=400,
            detail=f"Invalid language code. Available codes: {', '.join(get_available_language_codes())}",
        )

    document = uploaded_documents[document_id]
    document.language = language_code

    return {"document_id": document_id, "status": "updated"}


# OCR Endpoints


@app.post("/api/ocr/process", response_model=OCRResponse)
def process_ocr(request: OCRRequest):
    """Run OCR on an uploaded document"""
    if request.document_id not in uploaded_documents:
        raise HTTPException(status_code=404, detail="Document not found")

    try:
        document = uploaded_documents[request.document_id]
        run_ocr(document)

        return OCRResponse(
            document_id=document.id,
            pages_processed=document.page_num,
            language=document.language,
            status="completed",
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"OCR processing failed:: {str(e)}")


# search endpoints


@app.post("/api/search/exact", response_model=List[TextMatch])
def exact_search(request: SearchRequest):
    """Perform exact text search"""
    try:
        matches = request.app.state.exact_searcher.search(
            request.query, request.text, case_sensitive=request.case_sensitive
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
def semantic_search(request: SemanticSearchRequest):
    """Perform semantic text search."""
    try:
        searcher = request.app.state.semantic_searchers.get(request.language)
        if searcher is None:
            searcher = SemanticSearcher(request.language)
            request.app.state.semantic_searchers[request.language] = searcher

        matches = searcher.search(
            request.query,
            request.text,
            window_buffer_size=request.window_buffer_size,
            threshold=request.threshold,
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


@app.post("/api/rag/collections/add-documents")
def add_documents_to_collection(request: AddToCollectionRequest):
    """Add documents to a RAG collection."""
    try:
        documents = [
            uploaded_documents[doc_id]
            for doc_id in request.document_ids
            if doc_id in uploaded_documents
        ]

        if not documents:
            raise HTTPException(status_code=404, detail="No valid documents found")

        chunks_added = db_manager.add_documents(documents, request.collection_id)

        return {
            "collection_id": request.collection_id,
            "documents_added": len(documents),
            "chunks_added": chunks_added,
            "status": "success",
        }
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to add documents: {str(e)}"
        )


@app.get("/api/rag/collections")
def list_collections():
    """List all RAG collections."""
    try:
        collections = db_manager.list_collections()
        return {
            "collections": [
                {"collection_id": col_id, **db_manager.get_collection_info(col_id)}
                for col_id in collections
            ]
        }
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to list collections: {str(e)}"
        )


@app.delete("/api/rag/collections/{collection_id}")
def delete_collection(collection_id: str):
    """Delete a RAG collection."""
    try:
        db_manager.delete_collection(collection_id)
        return {"collection_id": collection_id, "status": "deleted"}
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Failed to delete collection: {str(e)}"
        )


@app.post("/api/rag/query", response_model=RAGQueryResponse)
def query_rag(request: RAGQueryRequest):
    """Query the RAG system with conversation history."""
    try:
        # Get or create conversation manager for this session
        if request.session_id not in conversation_managers:
            conversation_managers[request.session_id] = ConversationManager(rag_agent)

        manager = conversation_managers[request.session_id]
        answer = manager.add_user_message(request.query, request.collection_id)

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
