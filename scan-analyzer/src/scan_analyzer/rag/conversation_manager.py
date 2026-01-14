"""Conversation management for RAG interactions."""

from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional
from .exceptions import UnexpectedMessageRole, EmptyQueryError


class MessageRole(Enum):
    """Enumeration for message roles in a conversation."""

    AGENT = "agent"
    USER = "user"

    def opposite(self) -> "MessageRole":
        """Return the opposite role.

        Returns:
            MessageRole: AGENT if current is USER, USER if current is AGENT
        """
        return MessageRole.AGENT if self == MessageRole.USER else MessageRole.USER


@dataclass
class Message:
    """Represents a single message in a conversation.

    Attributes:
        role: The role of the message sender (AGENT or USER)
        text: The content of the message
        documents_ids: List of document IDs referenced in this message
    """

    role: MessageRole
    text: str
    documents_ids: List[int] = field(default_factory=list)

    def __str__(self) -> str:
        return f"{self.role.value}: {self.text}"


@dataclass
class Conversation:
    """Manages the state and flow of a conversation.

    Attributes:
        turn: The role expected to send the next message
        messages: List of all messages in the conversation
    """

    turn: MessageRole = MessageRole.AGENT
    messages: List[Message] = field(default_factory=list)

    def add_msg(self, msg: Message) -> None:
        """Add a message to the conversation.

        Args:
            msg: The message to add

        Raises:
            UnexpectedMessageRole: If the message role doesn't match the expected turn
        """
        if self.turn != msg.role:
            raise UnexpectedMessageRole(msg.role)

        self.messages.append(msg)
        self.turn = msg.role.opposite()

    def __str__(self) -> str:
        """Return a string representation of the conversation."""
        return "\n\n".join(str(msg) for msg in self.messages)


class ConversationManager:
    """Manages conversations between users and the RAG agent.

    This class handles the flow of messages, maintains conversation history,
    and coordinates with the RAG agent to generate responses.

    Attributes:
        opening_msg: Default greeting message
        agent: The RAG agent instance
        conversation: The current conversation state
    """

    opening_msg = "Hi! Enter your question to retrieve information from your documents."

    def __init__(self, rag_agent, opening_message: Optional[str] = None):
        """Initialize the conversation manager.

        Args:
            rag_agent: The RAG agent to use for generating responses
            opening_message: Optional custom opening message
        """
        self.agent = rag_agent
        self.conversation = Conversation()
        if opening_message:
            self.opening_msg = opening_message

        self._add_opening_message()

    def _add_opening_message(self) -> None:
        """Add the opening greeting message to the conversation."""
        opening_msg = Message(MessageRole.AGENT, self.opening_msg)
        self.conversation.add_msg(opening_msg)

    def add_user_message(self, msg: str, collection_id: str) -> str:
        """Process a user message and generate a response.

        Args:
            msg: The user's message text
            collection_id: The ID of the document collection to query

        Returns:
            str: The agent's response text

        Raises:
            EmptyQueryError: If the message is empty
            CollectionNotFoundError: If the collection doesn't exist
        """
        if not msg or not msg.strip():
            raise EmptyQueryError()

        agent_response = self.agent.query(
            query=msg, context=str(self.conversation), collection_id=collection_id
        )

        # User message added after agent response to avoid including message in context
        user_msg = Message(MessageRole.USER, msg, [])
        self.conversation.add_msg(user_msg)

        agent_msg = Message(MessageRole.AGENT, agent_response)
        self.conversation.add_msg(agent_msg)

        return agent_response

    def get_history(self) -> List[Message]:
        """Return the conversation history.

        Returns:
            List[Message]: All messages in the conversation
        """
        return self.conversation.messages

    def clear_history(self) -> None:
        """Clear the conversation history and reset with opening message."""
        self.conversation = Conversation()
        self._add_opening_message()




