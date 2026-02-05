"""
CLI entry point for the Klarna-style AI customer service assistant.

This module provides a simple chat interface that:
1. Initializes the LangGraph workflow
2. Sets up LangSmith tracing (via environment variables)
3. Runs an interactive chat loop

Usage:
    python -m src.main

Key concepts:
- Thread ID: Unique identifier for each conversation, enabling memory
- LangSmith tracing: Automatic if LANGCHAIN_TRACING_V2=true in environment
"""

# IMPORTANT: Load environment variables BEFORE importing modules that use them
# The ChatAnthropic client in nodes.py is initialized at import time,
# so ANTHROPIC_API_KEY must be available before that import happens
from dotenv import load_dotenv
load_dotenv()

import uuid
from langchain_core.messages import HumanMessage
from .graph.workflow import get_graph


def main():
    """
    Main entry point for the customer service CLI.

    Creates an interactive chat session where users can ask questions
    and receive AI-powered responses. The conversation history is
    maintained throughout the session.
    """
    # Create the graph instance
    print("Initializing AI Customer Service Assistant...")
    graph = get_graph()

    # Generate a unique thread ID for this conversation
    # This enables memory - each thread_id gets its own conversation history
    thread_id = str(uuid.uuid4())

    # Configuration for the graph invocation
    # The thread_id in configurable tells the checkpointer which conversation to load/save
    config = {"configurable": {"thread_id": thread_id}}

    print("\n" + "=" * 60)
    print("Welcome to the Klarna-Style AI Customer Service Assistant!")
    print("=" * 60)
    print("\nI can help you with:")
    print("  - Returns and refunds")
    print("  - Payment methods and Pay Later")
    print("  - Order tracking and shipping")
    print("  - Account management")
    print("  - Product information")
    print("\nType 'quit' or 'exit' to end the conversation.")
    print("-" * 60 + "\n")

    # Main chat loop
    while True:
        # Get user input
        try:
            user_input = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n\nGoodbye!")
            break

        # Check for exit commands
        if user_input.lower() in ["quit", "exit", "bye", "q"]:
            print("\nThank you for using our service. Goodbye!")
            break

        # Skip empty input
        if not user_input:
            continue

        # Invoke the graph with the user's message
        # The graph will:
        # 1. Route the query (classify intent)
        # 2. Retrieve relevant context
        # 3. Generate a response
        try:
            result = graph.invoke(
                {"messages": [HumanMessage(content=user_input)]},
                config=config
            )

            # Extract and display the assistant's response
            # The last message in the list is the AI's response
            if result["messages"]:
                assistant_message = result["messages"][-1]
                print(f"\nAssistant: {assistant_message.content}\n")

        except Exception as e:
            print(f"\nError processing your request: {e}")
            print("Please try again or rephrase your question.\n")


if __name__ == "__main__":
    main()
