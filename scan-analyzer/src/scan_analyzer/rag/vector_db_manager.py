"""Vector database manager for document storage and retrieval."""

from typing import List, Optional, Dict, Any

import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from langchain_text_splitters import RecursiveCharacterTextSplitter

from .exceptions import CollectionNotFoundError
from ..file_loaders import Document, Page


class VectorDBManager:
    """Manages vector database operations for document storage and retrieval.

    This class handles document chunking, embedding generation, and semantic search
    using ChromaDB and sentence transformers.

    Attributes:
        model: Sentence transformer model for generating embeddings
        client: ChromaDB client for database operations
        chunk_size: Default chunk size for text splitting
        chunk_overlap: Default overlap between chunks
    """

    def __init__(
        self,
        db_path: str,
        embedding_model: str = "all-MiniLM-L6-v2",
        chunk_size: int = 500,
        chunk_overlap: int = 50,
    ):
        """Initialize the vector database manager.

        Args:
            db_path: Path to the database directory
            embedding_model: Name of the sentence transformer model
            chunk_size: Default size of text chunks
            chunk_overlap: Default overlap between chunks

        Raises:
            ValueError: If chunk_size or chunk_overlap are invalid
        """
        if chunk_size <= 0:
            raise ValueError("chunk_size must be positive")
        if chunk_overlap < 0 or chunk_overlap >= chunk_size:
            raise ValueError("chunk_overlap must be non-negative and less than chunk_size")

        self.model = SentenceTransformer(embedding_model)
        self.client = chromadb.PersistentClient(
            path=db_path,
            settings=Settings(anonymized_telemetry=False)
        )
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def add_documents(
        self,
        documents: List[Any],
        collection_id: str,
        chunk_size: Optional[int] = None,
        overlap: Optional[int] = None,
    ) -> int:
        """Add documents to a collection with automatic chunking and embedding.

        Args:
            documents: List of document objects with pages
            collection_id: ID of the collection to add documents to
            chunk_size: Custom chunk size (uses default if None)
            overlap: Custom chunk overlap (uses default if None)

        Returns:
            int: Number of chunks added

        Raises:
            ValueError: If collection_id is empty or documents list is empty
        """
        if not collection_id or not collection_id.strip():
            raise ValueError("collection_id cannot be empty")
        if not documents:
            raise ValueError("documents list cannot be empty")

        chunk_size = chunk_size or self.chunk_size
        overlap = overlap or self.chunk_overlap

        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=overlap,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""],
        )

        collection = self.client.get_or_create_collection(collection_id)
        chunks_added = 0

        for document in documents:
            for page in document.pages:
                if page.text is None or not page.text.strip():
                    continue

                chunks = text_splitter.split_text(page.text)
                for chunk_idx, chunk in enumerate(chunks):
                    chunk_id = f"{document.id}-{page.page_idx}-{chunk_idx}"
                    chunk_embedding = self.model.encode(chunk).tolist()

                    self._collection_add(
                        collection=collection,
                        chunk_id=chunk_id,
                        chunk_embedding=chunk_embedding,
                        chunk=chunk,
                        document_id=document.id,
                        page=page,
                        chunk_idx=chunk_idx
                    )

                    chunks_added += 1

        return chunks_added

    def add_page(
        self,
        document_id: str,
        page: Page,
        collection_id: str,
        chunk_size: Optional[int] = None,
        overlap: Optional[int] = None
    ) -> int:
        """Add a single page to a collection with automatic chunking and embedding.

        Args:
            document_id: ID of the document this page belongs to
            page: Page object to add
            collection_id: ID of the collection to add the page to
            chunk_size: Custom chunk size (uses default if None)
            overlap: Custom chunk overlap (uses default if None)

        Returns:
            int: Number of chunks added

        Raises:
            ValueError: If collection_id is empty
        """
        if not collection_id or not collection_id.strip():
            raise ValueError("collection_id cannot be empty")

        chunk_size = chunk_size or self.chunk_size
        overlap = overlap or self.chunk_overlap

        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=overlap,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""],
        )

        collection = self.client.get_or_create_collection(collection_id)
        chunks_added = 0

        if page.text is None or not page.text.strip():
            return 0

        chunks = text_splitter.split_text(page.text)
        for chunk_idx, chunk in enumerate(chunks):
            chunk_id = f"{document_id}-{page.page_idx}-{chunk_idx}"
            chunk_embedding = self.model.encode(chunk).tolist()

            self._collection_add(
                collection=collection,
                chunk_id=chunk_id,
                chunk_embedding=chunk_embedding,
                chunk=chunk,
                document_id=document_id,
                page=page,
                chunk_idx=chunk_idx
            )

            chunks_added += 1

        return chunks_added

    def _collection_add(self, collection, chunk_id, chunk_embedding, chunk, document_id, page, chunk_idx):
        """Helper method to add a chunk to a collection.

        Args:
            collection: ChromaDB collection object
            chunk_id: Unique identifier for the chunk
            chunk_embedding: Embedding vector for the chunk
            chunk: Text content of the chunk
            document_id: ID of the document
            page: Page object
            chunk_idx: Index of the chunk within the page
        """
        collection.add(
            ids=[chunk_id],
            embeddings=[chunk_embedding],
            documents=[chunk],
            metadatas=[
                {
                    "doc": document_id,
                    "page": page.page_idx,
                    "chunk": chunk_idx,
                    "chunk_length": len(chunk),
                }
            ],
        )

    def remove_document(self, document_id: str, collection_id: str) -> None:
        """Remove all chunks of a document from a collection.

        Args:
            document_id: ID of the document to remove
            collection_id: ID of the collection

        Raises:
            CollectionNotFoundError: If collection doesn't exist
        """
        try:
            collection = self.client.get_collection(collection_id)
        except Exception:
            raise CollectionNotFoundError(collection_id)

        collection.delete(where={"doc": document_id})

    def remove_page(self, document_id: str, page_idx: int, collection_id: str) -> None:
        """Remove all chunks of a page in a given document from a collection.

        Args:
            document_id: ID of the document
            page_idx: Index of the page in the document
            collection_id: ID of the collection

        Raises:
            CollectionNotFoundError: If collection doesn't exist
        """
        try:
            collection = self.client.get_collection(collection_id)
        except Exception:
            raise CollectionNotFoundError(collection_id)

        collection.delete(where={
            "$and": [
               {"doc": document_id},
               {"page": page_idx}
            ]
        })

    def update_document(self, document: Any, collection_id: str) -> int:
        """Update a document in a collection by removing old chunks and adding new ones.

        Args:
            document: Document object to update
            collection_id: ID of the collection

        Returns:
            int: Number of chunks added
        """
        # Try to remove existing document chunks, but don't fail if collection doesn't exist
        try:
            self.remove_document(document.id, collection_id)
        except CollectionNotFoundError:
            # Collection doesn't exist yet, that's fine - we'll create it
            pass

        chunks_added = self.add_documents(
            documents=[document],
            collection_id=collection_id,
        )

        return chunks_added

    def update_page(self, document_id: str, page: Page, collection_id: str) -> int:
        """Update a page in a collection by removing old chunks and adding new ones.

        Args:
            document_id: ID of the document this page belongs to
            page: Page object with updated content
            collection_id: ID of the collection

        Returns:
            int: Number of chunks added
        """
        # Try to remove existing page chunks, but don't fail if collection doesn't exist
        try:
            self.remove_page(document_id, page.page_idx, collection_id)
        except CollectionNotFoundError:
            # Collection doesn't exist yet, that's fine - we'll create it
            pass

        chunks_added = self.add_page(
            document_id=document_id,
            page=page,
            collection_id=collection_id,
        )

        return chunks_added


    def search(
        self, query: str, collection_id: str, top_k: int = 3
    ) -> List[str]:
        """Search for relevant document chunks.

        Args:
            query: Search query text
            collection_id: ID of the collection to search
            top_k: Number of top results to return

        Returns:
            List[str]: List of relevant document chunks

        Raises:
            CollectionNotFoundError: If collection doesn't exist
            ValueError: If query is empty or top_k is invalid
        """
        if not query or not query.strip():
            raise ValueError("query cannot be empty")
        if top_k <= 0:
            raise ValueError("top_k must be positive")

        try:
            collection = self.client.get_collection(collection_id)
        except Exception:
            raise CollectionNotFoundError(collection_id)

        query_embedding = self.model.encode(query).tolist()

        results = collection.query(query_embeddings=[query_embedding], n_results=top_k)

        return results["documents"][0] if results["documents"] else []

    def delete_collection(self, collection_id: str) -> None:
        """Delete a collection from the database.

        Args:
            collection_id: ID of the collection to delete

        Raises:
            CollectionNotFoundError: If collection doesn't exist
        """
        try:
            self.client.delete_collection(collection_id)
        except Exception:
            raise CollectionNotFoundError(collection_id)

    def list_collections(self) -> List[str]:
        """List all collection IDs in the database.

        Returns:
            List[str]: List of collection IDs
        """
        collections = self.client.list_collections()
        return [col.name for col in collections]

    def get_collection_info(self, collection_id: str) -> Dict[str, Any]:
        """Get information about a collection.

        Args:
            collection_id: ID of the collection

        Returns:
            Dict containing collection metadata and count

        Raises:
            CollectionNotFoundError: If collection doesn't exist
        """
        try:
            collection = self.client.get_collection(collection_id)
            return {
                "name": collection.name,
                "count": collection.count(),
                "metadata": collection.metadata,
            }
        except Exception:
            raise CollectionNotFoundError(collection_id)

    def collection_exists(self, collection_id: str) -> bool:
        """Check if a collection exists.

        Args:
            collection_id: ID of the collection to check

        Returns:
            bool: True if collection exists, False otherwise
        """
        try:
            self.client.get_collection(collection_id)
            return True
        except Exception:
            return False
