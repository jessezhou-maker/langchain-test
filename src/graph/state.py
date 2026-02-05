"""
LangGraph state definition for the customer service assistant.

The state object is the central data structure that flows through the graph.
Each node can read from and write to this state, enabling information sharing
between different parts of the workflow.

Key concepts:
- TypedDict: Provides type hints for the state structure
- Annotated + add_messages: Special LangGraph reducer that appends new messages
  to the existing list instead of replacing it (important for chat history)
"""

from typing import Annotated, Literal
from typing_extensions import TypedDict
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage


class GraphState(TypedDict):
    """
    State object that flows through the LangGraph workflow.

    Attributes:
        messages: Conversation history. Uses add_messages reducer to accumulate
                  messages across turns rather than replacing them.
        query_category: Classification of the current query intent.
                       - "faq": Questions about policies, how-to, general info
                       - "product": Questions about specific products
                       - "general": Greetings, chitchat, unclear intent
        context: Retrieved information from FAQ or product data that's relevant
                to the current query. Used by the response generator.
        resolved: Whether the current query has been fully addressed.
                 Can be used for routing to human escalation if needed.
    """

    # The Annotated type with add_messages tells LangGraph to append new messages
    # to the existing list rather than replacing it. This is crucial for maintaining
    # conversation history across multiple turns.
    messages: Annotated[list[BaseMessage], add_messages]

    # Query classification - determines which retrieval path to take
    query_category: Literal["faq", "product", "general"]

    # Retrieved context from our knowledge base
    context: str

    # Flag indicating if the query was successfully resolved
    resolved: bool
