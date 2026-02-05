"""
LangGraph nodes for the customer service assistant.

Nodes are functions that take the current state and return updates to it.
Each node performs a specific task in the workflow:
1. Router: Classifies the query intent
2. Agent: Retrieves relevant context
3. Response: Generates the final answer

Key concepts:
- Nodes receive the full state but only return the fields they want to update
- LangGraph merges the returned updates with the existing state
- Using Claude for classification and response generation
"""

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from .state import GraphState
from ..tools.faq import search_faq, search_products


# Initialize the Claude model - used for classification and response generation
# Using claude-3-5-sonnet for a good balance of quality and speed
llm = ChatAnthropic(model="claude-sonnet-4-20250514", temperature=0)


def router_node(state: GraphState) -> dict:
    """
    Router node: Classifies the incoming query into a category.

    This node uses Claude to analyze the user's message and determine
    whether it's asking about:
    - FAQ: Policy questions, how-to guides, general information
    - Product: Questions about specific products or inventory
    - General: Greetings, thanks, or unclear queries

    The classification determines which retrieval strategy the agent node uses.

    Args:
        state: Current graph state containing conversation history

    Returns:
        dict with 'query_category' update
    """
    # Get the last user message - this is what we're classifying
    messages = state["messages"]
    last_message = messages[-1].content if messages else ""

    # System prompt for classification
    # We ask Claude to respond with just the category name for easy parsing
    classification_prompt = SystemMessage(content="""You are a query classifier for a customer service system.
Classify the user's message into one of these categories:
- "faq": Questions about policies, returns, payments, shipping, account help
- "product": Questions about specific products, pricing, availability, features
- "general": Greetings, thanks, unclear questions, or off-topic messages

Respond with ONLY the category name, nothing else.""")

    # Invoke Claude to classify
    response = llm.invoke([
        classification_prompt,
        HumanMessage(content=f"Classify this message: {last_message}")
    ])

    # Parse the response - default to "general" if unclear
    category = response.content.strip().lower()
    if category not in ["faq", "product", "general"]:
        category = "general"

    return {"query_category": category}


def agent_node(state: GraphState) -> dict:
    """
    Agent node: Retrieves relevant context based on query category.

    This node searches the appropriate knowledge base (FAQ or products)
    and adds the results to the state for the response generator.

    The retrieval is category-specific:
    - FAQ queries → search FAQ database
    - Product queries → search product catalog
    - General queries → no retrieval needed

    Args:
        state: Current graph state with query_category set

    Returns:
        dict with 'context' update containing retrieved information
    """
    messages = state["messages"]
    category = state.get("query_category", "general")
    last_message = messages[-1].content if messages else ""

    context = ""

    if category == "faq":
        # Search FAQ database for relevant answers
        faq_results = search_faq(last_message)
        if faq_results:
            context = "Relevant FAQ information:\n\n"
            for faq in faq_results:
                context += f"Q: {faq['question']}\nA: {faq['answer']}\n\n"
        else:
            context = "No specific FAQ found for this query."

    elif category == "product":
        # Search product catalog
        product_results = search_products(last_message)
        if product_results:
            context = "Relevant product information:\n\n"
            for product in product_results:
                stock_status = "In Stock" if product["in_stock"] else "Out of Stock"
                context += f"Product: {product['name']}\n"
                context += f"Price: ${product['price']}\n"
                context += f"Status: {stock_status}\n"
                context += f"Description: {product['description']}\n\n"
        else:
            context = "No specific products found matching this query."

    else:
        # General queries don't need specific context
        context = "This appears to be a general inquiry."

    return {"context": context}


def response_node(state: GraphState) -> dict:
    """
    Response node: Generates the final response to the user.

    This node takes the conversation history and retrieved context,
    then uses Claude to generate a helpful, professional response.

    The response is crafted to:
    - Directly address the user's question
    - Incorporate retrieved context naturally
    - Maintain a friendly, professional tone
    - Be concise but complete

    Args:
        state: Current graph state with messages and context

    Returns:
        dict with new AI message added to 'messages'
    """
    messages = state["messages"]
    context = state.get("context", "")
    category = state.get("query_category", "general")

    # Build the system prompt with context
    system_prompt = f"""You are a helpful, friendly customer service assistant for an e-commerce company.

Your role is to help customers with their questions about orders, returns, payments, products, and account management.

Guidelines:
- Be concise but thorough - answer the question completely in 2-3 sentences when possible
- Use a warm, professional tone
- If you have specific information from the knowledge base, use it
- If you don't have enough information to fully answer, acknowledge that and offer alternatives
- For product questions, include price and availability when relevant
- Never make up policies or product details - only use provided information

{f"Context from knowledge base:{chr(10)}{context}" if context else ""}"""

    # Convert our message history to the format Claude expects
    # We skip the system message and pass it separately
    chat_messages = [SystemMessage(content=system_prompt)]

    for msg in messages:
        chat_messages.append(msg)

    # Generate response
    response = llm.invoke(chat_messages)

    # Return the new message - LangGraph will append it to the messages list
    # because we used the add_messages reducer in our state definition
    return {
        "messages": [AIMessage(content=response.content)],
        "resolved": True
    }
