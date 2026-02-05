"""
LangGraph workflow construction for the customer service assistant.

This module builds the graph by connecting nodes with edges.
The workflow defines how data flows through the system:
    Input → Router → Agent → Response → Output

Key concepts:
- StateGraph: The container for our workflow, parameterized by our state type
- add_node: Registers a function as a processing step
- add_edge: Creates a connection between nodes
- START/END: Special markers for graph entry and exit points
- Checkpointing: Enables conversation memory across turns
"""

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from .state import GraphState
from .nodes import router_node, agent_node, response_node


def create_workflow(with_memory: bool = True):
    """
    Create and compile the customer service workflow graph.

    The graph structure is:
        START → router → agent → response → END

    This is a simple linear flow, but LangGraph supports:
    - Conditional edges (route based on state)
    - Cycles (for agent loops)
    - Parallel branches

    Args:
        with_memory: If True, enables checkpointing for multi-turn conversations.
                    Each thread_id gets its own conversation history.

    Returns:
        Compiled graph ready for invocation
    """
    # Create a new graph with our state schema
    # The StateGraph is parameterized by GraphState, which tells LangGraph
    # what shape the state object should have
    workflow = StateGraph(GraphState)

    # Add our three processing nodes
    # Each node is a function that takes state and returns state updates
    workflow.add_node("router", router_node)
    workflow.add_node("agent", agent_node)
    workflow.add_node("response", response_node)

    # Connect the nodes in sequence
    # START is a special marker indicating where the graph begins
    workflow.add_edge(START, "router")
    workflow.add_edge("router", "agent")
    workflow.add_edge("agent", "response")
    workflow.add_edge("response", END)

    # Compile the graph
    # If memory is enabled, we use MemorySaver for checkpointing
    # This allows the graph to remember previous conversations by thread_id
    if with_memory:
        # MemorySaver stores checkpoints in memory (lost when process ends)
        # For production, use SqliteSaver or PostgresSaver for persistence
        memory = MemorySaver()
        graph = workflow.compile(checkpointer=memory)
    else:
        graph = workflow.compile()

    return graph


def get_graph():
    """
    Get a pre-configured graph instance with memory enabled.

    This is a convenience function for the CLI and tests.

    Returns:
        Compiled graph with checkpointing enabled
    """
    return create_workflow(with_memory=True)
