from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional, List
import uuid

from .models import SessionModel, DocumentModel, PageModel


class SessionRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_session(self, session_id: str) -> Optional[SessionModel]:
        return self.db.query(SessionModel).filter(
            SessionModel.session_id == session_id
        ).first()

    def get_or_create_session(self, session_id: str, name: str = None) -> SessionModel:
        session = self.get_session(session_id)
        if not session:
            session = SessionModel(
                session_id=session_id,
                name=name or f"Session {session_id[-8:]}",
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            self.db.add(session)
            self.db.commit()
            self.db.refresh(session)
        return session

    def create_session(self, name: str = None) -> SessionModel:
        session_id = f"session_{uuid.uuid4().hex[:16]}"
        session = SessionModel(
            session_id=session_id,
            name=name or f"Session {session_id[-8:]}",
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)
        return session

    def get_all_sessions(self) -> List[SessionModel]:
        return self.db.query(SessionModel).order_by(
            SessionModel.updated_at.desc()
        ).all()

    def list_sessions(self) -> List[SessionModel]:
        return self.get_all_sessions()

    def update_session_name(self, session_id: str, name: str) -> Optional[SessionModel]:
        return self.update_session(session_id, name=name)

    def touch_session(self, session_id: str) -> Optional[SessionModel]:
        return self.update_session(session_id)

    def hard_delete_session(self, session_id: str) -> bool:
        return self.delete_session(session_id)

    def delete_session(self, session_id: str) -> bool:
        session = self.get_session(session_id)
        if session:
            self.db.delete(session)
            self.db.commit()
            return True
        return False

    def update_session(self, session_id: str, **kwargs) -> Optional[SessionModel]:
        session = self.get_session(session_id)
        if session:
            for key, value in kwargs.items():
                if hasattr(session, key):
                    setattr(session, key, value)
            session.updated_at = datetime.utcnow()
            self.db.commit()
            self.db.refresh(session)
        return session


class DocumentRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_document(self, document_id: str) -> Optional[DocumentModel]:
        return self.db.query(DocumentModel).filter(
            DocumentModel.document_id == document_id
        ).first()

    def get_documents_by_session(self, session_id: str) -> List[DocumentModel]:
        return self.db.query(DocumentModel).filter(
            DocumentModel.session_id == session_id
        ).order_by(DocumentModel.created_at.desc()).all()

    def create_document(
        self,
        document_id: str,
        session_id: str,
        file_name: str,
        language: str = "en",
        mime_type: str = None,
        file_data: bytes = None
    ) -> DocumentModel:
        document = DocumentModel(
            document_id=document_id,
            session_id=session_id,
            file_name=file_name,
            language=language,
            mime_type=mime_type,
            file_data=file_data,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        self.db.add(document)
        self.db.commit()
        self.db.refresh(document)

        # Update session timestamp
        session = self.db.query(SessionModel).filter(
            SessionModel.session_id == session_id
        ).first()
        if session:
            session.updated_at = datetime.utcnow()
            self.db.commit()

        return document

    def delete_document(self, document_id: str) -> bool:
        document = self.get_document(document_id)
        if document:
            self.db.delete(document)
            self.db.commit()
            return True
        return False

    def update_document(self, document_id: str, **kwargs) -> Optional[DocumentModel]:
        document = self.get_document(document_id)
        if document:
            for key, value in kwargs.items():
                if hasattr(document, key):
                    setattr(document, key, value)
            document.updated_at = datetime.utcnow()
            self.db.commit()
            self.db.refresh(document)
        return document


class PageRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_page(self, document_id: str, page_idx: int) -> Optional[PageModel]:
        return self.db.query(PageModel).filter(
            PageModel.document_id == document_id,
            PageModel.page_idx == page_idx
        ).first()

    def get_pages_by_document(self, document_id: str) -> List[PageModel]:
        return self.db.query(PageModel).filter(
            PageModel.document_id == document_id
        ).order_by(PageModel.page_idx).all()

    def create_page(
        self,
        document_id: str,
        page_idx: int,
        text: str = None,
        image_data: bytes = None,
        ocr_completed: bool = False
    ) -> PageModel:
        page = PageModel(
            document_id=document_id,
            page_idx=page_idx,
            text=text,
            image_data=image_data,
            ocr_completed=ocr_completed
        )
        self.db.add(page)
        self.db.commit()
        self.db.refresh(page)
        return page

    def update_page(self, document_id: str, page_idx: int, **kwargs) -> Optional[PageModel]:
        page = self.get_page(document_id, page_idx)
        if page:
            for key, value in kwargs.items():
                if hasattr(page, key):
                    setattr(page, key, value)
            self.db.commit()
            self.db.refresh(page)
        return page

    def update_page_text(self, document_id: str, page_idx: int, text: str, ocr_completed: bool = True) -> Optional[PageModel]:
        return self.update_page(document_id, page_idx, text=text, ocr_completed=ocr_completed)