"""RAG (Retrieval-Augmented Generation) module for document-based question answering."""

from .vector_db_manager import VectorDBManager
from .rag_agent import RAGAgent
from .conversation_manager import ConversationManager, Message, MessageRole, Conversation
from .exceptions import UnexpectedMessageRole, CollectionNotFoundError, EmptyQueryError


__all__ = [
    "VectorDBManager",
    "RAGAgent",
    "ConversationManager",
    "Message",
    "MessageRole",
    "Conversation",
    "UnexpectedMessageRole",
    "CollectionNotFoundError",
    "EmptyQueryError",
]