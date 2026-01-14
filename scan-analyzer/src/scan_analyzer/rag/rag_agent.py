"""RAG Agent for answering questions using document retrieval and generation."""

import os
from typing import Optional

import google.generativeai as genai
from dotenv import load_dotenv

from .exceptions import EmptyQueryError, CollectionNotFoundError


class RAGAgent:
    """RAG (Retrieval-Augmented Generation) agent for document-based Q&A.

    This agent combines vector database retrieval with language model generation
    to answer questions based on document content.

    Attributes:
        db_manager: Vector database manager for document retrieval
        model: Generative AI model for query optimization and answer generation
        top_k: Number of top documents to retrieve
        db_query_prompt: Prompt template for optimizing search queries
        answer_prompt: Prompt template for generating answers
    """

    db_query_prompt = """
You are a search query optimizer for a vector database.

Task: Create an effective search query based on the user's question and conversation context.

Conversation Context:
{context}

Current Question: {query}

Instructions:
- Consider the conversation history
- Resolve pronouns and references (e.g., "it", "this", "that company")
- Include implicit information from context
- Create a standalone, complete search query

Search Query:
"""

    answer_prompt = """You are an AI assistant that answers questions based on provided document excerpts.

## Guidelines:
1. **Language**: Always respond in the SAME language as the user's question
2. **Accuracy**: Base your answer ONLY on the provided context - do not use external knowledge
3. **Clarity**: Structure your answer clearly with relevant details
4. **Citations**: When quoting, use quotation marks
5. **Honesty**: If the context is insufficient, explicitly state: "The provided documents do not contain enough information to answer this question"
6. **Synthesis**: If multiple excerpts are relevant, combine them coherently

## Context Documents:
{context}

## Question:
{query}

## Your Answer (in the same language as the question):"""

    def __init__(
        self,
        db_manager,
        model: str = "gemini-2.5-flash-lite",
        api_key: Optional[str] = None,
        top_k: int = 8,
    ):
        """Initialize the RAG agent.

        Args:
            db_manager: Vector database manager instance
            model: Name of the generative AI model to use
            api_key: Google API key (if None, loads from environment)
            top_k: Number of top documents to retrieve

        Raises:
            ValueError: If API key is not provided and not found in environment
        """
        self.db_manager = db_manager

        if top_k <= 0:
            raise ValueError("top_k must be positive")
        self.top_k = top_k

        # Load environment variables if needed
        if api_key is None:
            load_dotenv()
            api_key = os.environ.get("GOOGLE_API_KEY")

        if not api_key:
            raise ValueError(
                "Google API key must be provided either as parameter or in environment (GOOGLE_API_KEY)"
            )

        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model)

    def query(self, query: str, context: str, collection_id: str) -> str:
        """Answer a query using retrieved documents and generation.

        Args:
            query: The user's question
            context: Conversation history context
            collection_id: ID of the document collection to search

        Returns:
            str: Generated answer to the query

        Raises:
            EmptyQueryError: If query is empty
            CollectionNotFoundError: If collection doesn't exist
            Exception: If generation fails
        """
        if not query or not query.strip():
            raise EmptyQueryError()

        try:
            # Generate optimized search query
            db_query_response = self.model.generate_content(
                self.db_query_prompt.format(context=context, query=query)
            )

            # Retrieve relevant documents
            retrieval_results = self.db_manager.search(
                db_query_response.text, collection_id, top_k=self.top_k
            )

            if not retrieval_results:
                return "I couldn't find any relevant information in the documents to answer your question."

            context_documents = "\n\n".join(retrieval_results)

            # Generate answer based on retrieved documents
            answer_response = self.model.generate_content(
                self.answer_prompt.format(context=context_documents, query=query)
            )

            return answer_response.text

        except Exception as e:
            # Re-raise known exceptions
            if isinstance(e, (EmptyQueryError, CollectionNotFoundError)):
                raise
            # Wrap unknown exceptions
            raise Exception(f"Error generating response: {str(e)}") from e

    def set_top_k(self, top_k: int) -> None:
        """Set the number of documents to retrieve.

        Args:
            top_k: New number of documents to retrieve

        Raises:
            ValueError: If top_k is not positive
        """
        if top_k <= 0:
            raise ValueError("top_k must be positive")
        self.top_k = top_k



