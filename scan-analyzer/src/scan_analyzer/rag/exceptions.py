"""Custom exceptions for the RAG module."""


class UnexpectedMessageRole(Exception):
    """Exception raised when a message is received from an unexpected role."""

    def __init__(self, role):
        super().__init__(f"Expected message from role {role.opposite()} but got {role}")


class CollectionNotFoundError(Exception):
    """Exception raised when a requested collection doesn't exist."""

    def __init__(self, collection_id: str):
        super().__init__(f"Collection '{collection_id}' not found in the database")


class EmptyQueryError(Exception):
    """Exception raised when an empty query is provided."""

    def __init__(self):
        super().__init__("Query cannot be empty")
