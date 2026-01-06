from sqlalchemy import Column, String, Text, DateTime, Boolean, ForeignKey, LargeBinary, Integer
from sqlalchemy.orm import relationship, declarative_base
from datetime import datetime

Base = declarative_base()


class SessionModel(Base):
    __tablename__ = "sessions"

    session_id = Column(String(255), primary_key=True)
    name = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationship to documents
    documents = relationship("DocumentModel", back_populates="session", cascade="all, delete-orphan")


class DocumentModel(Base):
    __tablename__ = "documents"

    document_id = Column(String(255), primary_key=True)
    session_id = Column(String(255), ForeignKey("sessions.session_id", ondelete="CASCADE"), nullable=False)
    file_name = Column(String(512), nullable=False)
    language = Column(String(10), default="en")
    mime_type = Column(String(128), nullable=True)
    file_data = Column(LargeBinary, nullable=True)  # Store original file
    ocr_completed = Column(Boolean, default=False)  # This was missing
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    session = relationship("SessionModel", back_populates="documents")
    pages = relationship("PageModel", back_populates="document", cascade="all, delete-orphan")


class PageModel(Base):
    __tablename__ = "pages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    document_id = Column(String(255), ForeignKey("documents.document_id", ondelete="CASCADE"), nullable=False)
    page_idx = Column(Integer, nullable=False)
    text = Column(Text, nullable=True)
    image_data = Column(LargeBinary, nullable=True)  # Store page image
    ocr_completed = Column(Boolean, default=False)

    # Relationship
    document = relationship("DocumentModel", back_populates="pages")