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
from .db import db_manager as postgres_db
from .db.repositories import SessionRepository, DocumentRepository, PageRepository
from sqlalchemy.orm import Session as DBSession
import os
import io
from pathlib import Path

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("Starting up...")
    postgres_db.create_tables()  # Create PostgreSQL tables
    yield
    # Shutdown
    print("Shutting down...")


app = FastAPI(title="Scan Analyzer API", version="0.0.1", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.state.exact_searcher = ExactSearcher()
app.state.semantic_searchers = {}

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


class SessionResponse(BaseModel):
    id: str
    name: str
    created_at: str
    updated_at: str
    document_count: int


class RenameSessionRequest(BaseModel):
    name: str

# Session-based nested data structures
uploaded_documents = {}  # session_id -> {document_id -> Document}


def get_db():
    db = postgres_db.SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ============================================
# FastAPI Dependencies for Session Management
# ============================================

def validate_session_id(session_id: str) -> str:
    """Validate and sanitize session_id"""
    if not session_id or session_id.strip() == "":
        raise HTTPException(status_code=400, detail="session_id is required")

    if "/" in session_id or "\\" in session_id or ".." in session_id:
        raise HTTPException(status_code=400, detail="Invalid session_id format")

    if len(session_id) > 100:
        raise HTTPException(status_code=400, detail="session_id too long")

    return session_id.strip()

def get_session_id(x_session_id: str = Header(..., description="Session ID for user isolation")) -> str:
    """Extract and validate session_id from HTTP header"""
    return validate_session_id(x_session_id)

def get_document_from_session(document_id: str, session_id: str, db: DBSession = None) -> Document:
    """Get document and verify session ownership - checks memory first, then database"""
    # check in-memory
    if session_id in uploaded_documents and document_id in uploaded_documents[session_id]:
        return uploaded_documents[session_id][document_id]

    # try to restore from database
    if db is not None:
        document_repo = DocumentRepository(db)
        db_document = document_repo.get_document(document_id)

        if db_document:
            if db_document.session_id != session_id:
                print(f"Warning: Document {document_id} belongs to session {db_document.session_id}, but requested by {session_id}. Adopting document to new session.")
                try:
                    session_repo = SessionRepository(db)
                    session_repo.get_or_create_session(session_id)
                    db_document.session_id = session_id
                    db.commit()
                    db.refresh(db_document)
                except Exception as e:
                    print(f"Failed to adopt document: {e}")

            if not db_document.file_data:
                print(f"Error: Document {document_id} has no file_data in database")
                raise HTTPException(status_code=404, detail="Document data missing")

            suffix = Path(db_document.file_name).suffix
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp_file:
                tmp_file.write(db_document.file_data)
                tmp_path = tmp_file.name

            try:
                document = load_file(tmp_path)
                document.id = document_id
                document.file_name = db_document.file_name
                document.language = db_document.language
                for idx, page in enumerate(document.pages):
                    page.page_idx = idx

                if getattr(db_document, "ocr_completed", False):
                    document.ocr_language_used = db_document.language

                page_repo = PageRepository(db)
                db_pages = page_repo.get_pages_by_document(document_id)

                if len(db_pages) > len(document.pages):
                    print(f"Warning: DB has {len(db_pages)} pages but loaded file has {len(document.pages)}")

                for db_page in db_pages:
                    if db_page.page_idx < len(document.pages):
                        page = document.pages[db_page.page_idx]
                        page.text = db_page.text
                        page.page_idx = db_page.page_idx

                if session_id not in uploaded_documents:
                    uploaded_documents[session_id] = {}
                uploaded_documents[session_id][document_id] = document

                return document
            except Exception as e:
                print(f"Error restoring document {document_id}: {e}")
                raise HTTPException(status_code=500, detail=f"Failed to restore document: {str(e)}")
            finally:
                if os.path.exists(tmp_path):
                    os.unlink(tmp_path)
        else:
            print(f"Document {document_id} not found in database")

    raise HTTPException(status_code=404, detail="Document not found")


@app.get("/")
def read_root():
    return {"message": "Scan Analyzer API", "version": "0.0.1"}


# ============================================
# Session Management Endpoints
# ============================================

@app.get("/api/sessions", response_model=List[SessionResponse])
def list_sessions(db: DBSession = Depends(get_db)):
    """List all sessions"""
    repo = SessionRepository(db)
    sessions = repo.list_sessions()

    return [
        SessionResponse(
            id=s.session_id,  # FIX: Changed s.id to s.session_id
            name=s.name,
            created_at=s.created_at.isoformat() if s.created_at else "",
            updated_at=s.updated_at.isoformat() if s.updated_at else "",
            document_count=len(s.documents) if s.documents else 0
        )
        for s in sessions
    ]


@app.post("/api/sessions", response_model=SessionResponse)
def create_session(name: str = Form("New Session"), db: DBSession = Depends(get_db)):
    """Create a new session"""
    repo = SessionRepository(db)
    session = repo.create_session(name=name)
    db.commit()
    db.refresh(session)
    return SessionResponse(
        id=session.session_id,  # FIX: Changed session.id to session.session_id
        name=session.name,
        created_at=session.created_at.isoformat() if session.created_at else "",
        updated_at=session.updated_at.isoformat() if session.updated_at else "",
        document_count=0
    )


@app.get("/api/sessions/{session_id}", response_model=SessionResponse)
def get_session(session_id: str, db: DBSession = Depends(get_db)):
    """Get session details"""
    repo = SessionRepository(db)
    session = repo.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    return SessionResponse(
        id=session.session_id,  # FIX: Changed session.id to session.session_id
        name=session.name,
        created_at=session.created_at.isoformat() if session.created_at else "",
        updated_at=session.updated_at.isoformat() if session.updated_at else "",
        document_count=len(session.documents) if session.documents else 0
    )

@app.put("/api/sessions/{session_id}/rename")
def rename_session(session_id: str, request: RenameSessionRequest, db: DBSession = Depends(get_db)):
    """Rename a session"""
    repo = SessionRepository(db)
    session = repo.update_session_name(session_id, request.name)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    db.commit()
    return {"status": "renamed", "session_id": session_id, "name": request.name}


@app.delete("/api/sessions/{session_id}")
def delete_session(session_id: str, db: DBSession = Depends(get_db)):
    """Delete a session"""
    repo = SessionRepository(db)

    if session_id in uploaded_documents:
        del uploaded_documents[session_id]

    try:
        if db_manager.collection_exists(session_id):
            db_manager.client.delete_collection(session_id)
    except Exception:
        pass

    if session_id in conversation_managers:
        del conversation_managers[session_id]

    if repo.hard_delete_session(session_id):
        db.commit()
        return {"status": "deleted", "session_id": session_id}
    raise HTTPException(status_code=404, detail="Session not found")


@app.get("/api/sessions/{session_id}/documents")
def get_session_documents(session_id: str, db: DBSession = Depends(get_db)):
    """Get all documents for a session with their pages"""
    doc_repo = DocumentRepository(db)
    page_repo = PageRepository(db)

    documents = doc_repo.get_documents_by_session(session_id)

    result = []
    for doc in documents:
        # FIX: Use doc.document_id not doc.id
        pages = page_repo.get_pages_by_document(doc.document_id)
        result.append({
            "document_id": doc.document_id,
            "file_name": doc.file_name,
            "language": doc.language,
            "page_count": len(pages),
            "ocr_completed": doc.ocr_completed,
            "pages": [
                {
                    "page_idx": p.page_idx,
                    "text": p.text,
                    "ocr_completed": p.ocr_completed
                }
                for p in sorted(pages, key=lambda x: x.page_idx)
            ]
        })

    return {"documents": result}


@app.post("/api/sessions/{session_id}/restore")
def restore_session(session_id: str, db: DBSession = Depends(get_db)):
    """Restore a session's documents into memory"""
    session_repo = SessionRepository(db)
    doc_repo = DocumentRepository(db)
    page_repo = PageRepository(db)

    session = session_repo.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    if session_id not in uploaded_documents:
        uploaded_documents[session_id] = {}

    db_documents = doc_repo.get_documents_by_session(session_id)
    restored_count = 0

    for db_doc in db_documents:
        if db_doc.id in uploaded_documents[session_id]:
            continue

        if db_doc.file_data:
            try:
                suffix = Path(db_doc.file_name).suffix
                with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp_file:
                    tmp_file.write(db_doc.file_data)
                    tmp_path = tmp_file.name

                document = load_file(tmp_path)
                document.language = db_doc.language

                db_pages = page_repo.get_pages_by_document(db_doc.id)
                for db_page in db_pages:
                    if db_page.page_idx < len(document.pages):
                        document.pages[db_page.page_idx].text = db_page.text

                uploaded_documents[session_id][db_doc.id] = document

                try:
                    db_manager.add_documents([document], session_id)
                except Exception:
                    pass
                os.unlink(tmp_path)
                restored_count += 1
            except Exception as e:
                print(f"Failed to restore document {db_doc.id}: {e}")

    session_repo.touch_session(session_id)

    return {
        "status": "restored",
        "session_id": session_id,
        "documents_restored": restored_count
    }

# endpoints for file loading


@app.get("/api/documents/languages")
def get_available_languages():
    """Get list of available OCR languages"""
    return {"languages": get_all_languages()}


@app.post("/api/documents/upload")
async def upload_document(
    file: UploadFile = File(...),
    language: str = Form("en"),
    session_id: str = Depends(get_session_id),
    db: DBSession = Depends(postgres_db.get_db)
):
    """Upload a document (image or PDF) for OCR processing"""
    try:
        contents = await file.read()

        suffix = Path(file.filename).suffix
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp_file:
            tmp_file.write(contents)
            tmp_path = tmp_file.name

        try:
            document = load_file(tmp_path)
            document.file_name = file.filename
            document.language = language
        finally:
            os.unlink(tmp_path)

        if session_id not in uploaded_documents:
            uploaded_documents[session_id] = {}
        uploaded_documents[session_id][document.id] = document

        session_repo = SessionRepository(db)
        document_repo = DocumentRepository(db)
        page_repo = PageRepository(db)

        session_repo.get_or_create_session(session_id)

        db_document = document_repo.create_document(
            document_id=document.id,
            session_id=session_id,
            file_name=file.filename,
            language=language,
            mime_type=file.content_type,
            file_data=contents
        )

        for idx, page in enumerate(document.pages):
            image_data = None
            if hasattr(page, 'image') and page.image is not None:
                if isinstance(page.image, Image.Image):
                    img_byte_arr = io.BytesIO()
                    page.image.save(img_byte_arr, format='PNG')
                    image_data = img_byte_arr.getvalue()
                elif isinstance(page.image, bytes):
                    image_data = page.image

            page_repo.create_page(
                document_id=document.id,
                page_idx=idx,
                text=page.text if hasattr(page, 'text') else None,
                image_data=image_data,
                ocr_completed=False
            )

        db.commit()

        return DocumentUploadResponse(
            document_id=document.id,
            file_name=file.filename,
            page_count=document.page_num,
            language=document.language,
            status="uploaded",
        )

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/documents/{document_id}")
async def get_document(
    document_id: str,
    session_id: str = Depends(get_session_id),
    db: DBSession = Depends(postgres_db.get_db)
):
    """Get document info"""
    # First try in-memory
    if session_id in uploaded_documents and document_id in uploaded_documents[session_id]:
        document = uploaded_documents[session_id][document_id]
        return {
            "document_id": document.id,
            "file_name": document.file_name if hasattr(document, 'file_name') else "unknown",
            "pages": [
                {
                    "page_idx": idx,
                    "text": page.text if hasattr(page, 'text') else None,
                }
                for idx, page in enumerate(document.pages)
            ]
        }

    # Then try PostgreSQL
    document_repo = DocumentRepository(db)
    page_repo = PageRepository(db)

    db_document = document_repo.get_document(document_id)
    if not db_document:
        raise HTTPException(status_code=404, detail="Document not found")

    pages = page_repo.get_pages_by_document(document_id)

    return {
        "document_id": db_document.document_id,
        "file_name": db_document.file_name,
        "language": db_document.language,
        "pages": [
            {
                "page_idx": p.page_idx,
                "text": p.text,
                "ocrCompleted": p.ocr_completed
            }
            for p in pages
        ]
    }




@app.delete("/api/documents/{document_id}")
def delete_document(
    document_id: str,
    session_id: str = Depends(get_session_id),
    db: DBSession = Depends(get_db)
):
    """Delete document from the session"""
    if session_id in uploaded_documents and document_id in uploaded_documents[session_id]:
        del uploaded_documents[session_id][document_id]

    try:
        db_manager.remove_document(document_id, session_id)
    except Exception:
        pass

    doc_repo = DocumentRepository(db)
    if not doc_repo.delete_document(document_id):
        raise HTTPException(status_code=404, detail="Document not found")

    db.commit()
    return {"status": "deleted", "document_id": document_id}

@app.get("/api/documents/{document_id}")
def get_document_info(
    document_id: str,
    session_id: str = Depends(get_session_id),
    db: DBSession = Depends(get_db)
):
    """Get info about uploaded content"""
    doc = get_document_from_session(document_id, session_id, db)

    return {
        "document_id": doc.id,
        "file_path": doc.file_path,
        "page_count": doc.page_num,
        "language": doc.language,
        "ocr_read": doc.ocr_language_used is not None,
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
def list_documents(
    session_id: str = Depends(get_session_id),
    db: DBSession = Depends(get_db)
):
    """List documents for a specific session"""
    # 1. Check in-memory first (for active session)
    session_docs = uploaded_documents.get(session_id, {})
    if session_docs:
        return {
            "documents": [
                {
                    "document_id": doc.id,
                    "file_name": doc.file_name,
                    "page_count": doc.page_num,
                    "language": doc.language,
                    "ocr_read": doc.ocr_language_used is not None,
                    "ocr_language_used": doc.ocr_language_used,
                    "status": "ready"
                }
                for doc in session_docs.values()
            ]
        }

    # 2. Fallback to Database
    repo = DocumentRepository(db)
    docs = repo.get_documents_by_session(session_id)

    return {
        "documents": [
            {
                # Handle both SQLAlchemy model (.id) and Pydantic/Dict keys
                "document_id": str(getattr(doc, "id", "")),
                "file_name": getattr(doc, "file_name", "Unknown Document"),
                "page_count": getattr(doc, "page_count", 0),
                "language": getattr(doc, "language", "en"),
                "ocr_read": getattr(doc, "ocr_completed", False),
                "ocr_language_used": getattr(doc, "language", None) if getattr(doc, "ocr_completed", False) else None,
                "status": "stored"
            }
            for doc in docs
        ]
    }


@app.get("/api/documents/{document_id}/text")
def get_document_text(
    document_id: str,
    session_id: str = Depends(get_session_id),
    page_idx: Optional[int] = None,
    db: DBSession = Depends(get_db)
):
    """Get text from a document"""
    document = get_document_from_session(document_id, session_id, db)

    if page_idx is not None:
        if page_idx >= len(document.pages):
            raise HTTPException(status_code=404, detail="Page not found")
        return {"page_idx": page_idx, "text": document.pages[page_idx].text}

    full_text = "\n\n".join(page.text if page.text else "" for page in document.pages)

    return {
        "document_id": document.id,
        "text": full_text,
        "pages": [
            {"page_idx": idx, "text": page.text} for idx, page in enumerate(document.pages)
        ],
    }


@app.post("/api/documents/{document_id}/page/{page_idx}/text")
def update_page_text(
    document_id: str,
    page_idx: int,
    request: UpdatePageTextRequest,
    session_id: str = Depends(get_session_id),
    db: DBSession = Depends(get_db)
):
    """Update text for a specific page and sync to session collection"""
    document = get_document_from_session(document_id, session_id, db)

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
        print(f"Vector DB update failed: {e}")

    page_repo = PageRepository(db)
    page_repo.update_page_text(document_id, page_idx, request.text, ocr_completed=True)
    db.commit()
    return {
        "document_id": document.id,
        "page_idx": page_idx,
        "status": "updated"
    }


@app.post("/api/documents/{document_id}/language/{language_code}")
def set_document_language(
    document_id: str,
    language_code: str,
    session_id: str = Depends(get_session_id),
    db: DBSession = Depends(get_db)
):
    """Set documents language"""
    document = get_document_from_session(document_id, session_id, db)

    if not is_valid_language_code(language_code):
        raise HTTPException(status_code=400, detail=f"Invalid language code. Available codes: {', '.join(get_available_language_codes())}")

    document.language = language_code

    repo = DocumentRepository(db)
    repo.update_document(document_id, language=language_code)
    db.commit()

    return {
        "document_id": document.id,
        "status": "updated"
    }


@app.post("/api/documents/{document_id}/ocr")
async def process_ocr(
    document_id: str,
    session_id: str = Depends(get_session_id),
    db: DBSession = Depends(postgres_db.get_db)
):
    """Run OCR on a document"""
    document = None

    if session_id in uploaded_documents and document_id in uploaded_documents[session_id]:
        document = uploaded_documents[session_id][document_id]

    if document is None:
        document_repo = DocumentRepository(db)
        db_document = document_repo.get_document(document_id)

        if not db_document:
            raise HTTPException(status_code=404, detail="Document not found")

        if db_document.file_data:
            suffix = Path(db_document.file_name).suffix
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp_file:
                tmp_file.write(db_document.file_data)
                tmp_path = tmp_file.name

            try:
                document = load_file(tmp_path)
                document.id = document_id
                document.file_name = db_document.file_name
                document.language = db_document.language

                for idx, page in enumerate(document.pages):
                    page.page_idx = idx

                if session_id not in uploaded_documents:
                    uploaded_documents[session_id] = {}
                uploaded_documents[session_id][document_id] = document
            finally:
                os.unlink(tmp_path)
        else:
            raise HTTPException(status_code=404, detail="Document file data not found")

    if document is None:
        raise HTTPException(status_code=404, detail="Document not found")

    try:
        processed_document = run_ocr(document)

        page_repo = PageRepository(db)
        results = []

        for idx, page in enumerate(processed_document.pages):

            page.page_idx = idx

            page_repo.update_page_text(document_id, idx, page.text, ocr_completed=True)

            results.append({
                "page_idx": idx,
                "text": page.text
            })

        document_repo = DocumentRepository(db)
        document_repo.update_document(document_id, ocr_completed=True)

        try:
            db_manager.update_document(
                document=processed_document,
                collection_id=session_id
            )
        except Exception as e:
            print(f"Vector DB update failed: {e}")

        if session_id not in uploaded_documents:
            uploaded_documents[session_id] = {}
        uploaded_documents[session_id][document_id] = processed_document

        db.commit()

        return {
            "document_id": document_id,
            "pages_processed": len(results),
            "language": processed_document.ocr_language_used or document.language,
            "status": "completed",
            "pages": results
        }

    except Exception as e:
        db.rollback()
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
        # Use session_id from header, not from request body
        actual_session_id = session_id

        if not db_manager.collection_exists(actual_session_id):
            # Try to create collection and index existing documents
            session_docs = uploaded_documents.get(actual_session_id, {})
            if session_docs:
                # Index documents that have OCR text
                docs_with_text = [
                    doc for doc in session_docs.values()
                    if any(page.text for page in doc.pages)
                ]
                if docs_with_text:
                    db_manager.add_documents(docs_with_text, actual_session_id)
                else:
                    raise HTTPException(
                        status_code=404,
                        detail=f"No documents with OCR text found. Please run OCR on your documents first."
                    )
            else:
                raise HTTPException(
                    status_code=404,
                    detail=f"No documents found for session. Upload documents first."
                )

        if actual_session_id not in conversation_managers:
            conversation_managers[actual_session_id] = ConversationManager(rag_agent)

        manager = conversation_managers[actual_session_id]
        answer = manager.add_user_message(request.query, actual_session_id)

        return RAGQueryResponse(answer=answer, session_id=actual_session_id)
    except HTTPException:
        raise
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
