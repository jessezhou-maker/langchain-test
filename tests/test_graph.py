"""
Tests for the customer service assistant graph.

These tests verify:
1. Graph construction and compilation
2. State management
3. Node functionality
4. Search tools

Run with: pytest tests/
"""

import pytest
from langchain_core.messages import HumanMessage, AIMessage

from src.graph.state import GraphState
from src.graph.workflow import create_workflow
from src.tools.faq import search_faq, search_products, _extract_keywords


class TestSearchTools:
    """Tests for FAQ and product search functionality."""

    def test_extract_keywords_basic(self):
        """Keywords should be extracted with stop words removed."""
        keywords = _extract_keywords("How do I return an item?")
        assert "return" in keywords
        assert "item" in keywords
        # Stop words should be filtered
        assert "how" not in keywords
        assert "do" not in keywords

    def test_extract_keywords_punctuation(self):
        """Punctuation should be stripped from keywords."""
        keywords = _extract_keywords("What's the price?")
        assert "price" in keywords
        assert "price?" not in keywords

    def test_search_faq_returns_results(self):
        """FAQ search should return relevant results for known topics."""
        results = search_faq("How do I return something?")
        assert len(results) > 0
        # Should find return-related FAQ
        assert any("return" in r["question"].lower() for r in results)

    def test_search_faq_returns_empty_for_nonsense(self):
        """FAQ search should return empty for unmatched queries."""
        results = search_faq("xyzzy foobar bazqux")
        assert len(results) == 0

    def test_search_faq_respects_top_k(self):
        """FAQ search should respect the top_k limit."""
        results = search_faq("payment refund return", top_k=2)
        assert len(results) <= 2

    def test_search_products_returns_results(self):
        """Product search should return relevant results."""
        results = search_products("wireless headphones")
        assert len(results) > 0
        assert any("headphones" in p["name"].lower() for p in results)

    def test_search_products_includes_details(self):
        """Product results should include all required fields."""
        results = search_products("sneakers")
        assert len(results) > 0
        product = results[0]
        assert "name" in product
        assert "price" in product
        assert "in_stock" in product
        assert "description" in product


class TestGraphConstruction:
    """Tests for graph construction and compilation."""

    def test_create_workflow_compiles(self):
        """Workflow should compile without errors."""
        graph = create_workflow(with_memory=False)
        assert graph is not None

    def test_create_workflow_with_memory(self):
        """Workflow should compile with memory enabled."""
        graph = create_workflow(with_memory=True)
        assert graph is not None


class TestGraphInvocation:
    """Integration tests for the full graph workflow."""

    @pytest.fixture
    def graph(self):
        """Create a fresh graph instance for each test."""
        return create_workflow(with_memory=False)

    def test_graph_handles_faq_query(self, graph):
        """Graph should process FAQ queries and return responses."""
        result = graph.invoke({
            "messages": [HumanMessage(content="How do I return an item?")]
        })

        assert "messages" in result
        assert len(result["messages"]) >= 2  # Input + response
        assert isinstance(result["messages"][-1], AIMessage)
        assert len(result["messages"][-1].content) > 0

    def test_graph_handles_product_query(self, graph):
        """Graph should process product queries and return responses."""
        result = graph.invoke({
            "messages": [HumanMessage(content="Tell me about the wireless headphones")]
        })

        assert "messages" in result
        assert isinstance(result["messages"][-1], AIMessage)

    def test_graph_handles_greeting(self, graph):
        """Graph should handle greetings appropriately."""
        result = graph.invoke({
            "messages": [HumanMessage(content="Hello!")]
        })

        assert "messages" in result
        response = result["messages"][-1].content.lower()
        # Should acknowledge and offer help
        assert "help" in response or "assist" in response or "hello" in response

    def test_graph_sets_query_category(self, graph):
        """Graph should classify queries into categories."""
        result = graph.invoke({
            "messages": [HumanMessage(content="What payment methods do you accept?")]
        })

        assert "query_category" in result
        assert result["query_category"] in ["faq", "product", "general"]

    def test_graph_provides_context(self, graph):
        """Graph should retrieve and include context."""
        result = graph.invoke({
            "messages": [HumanMessage(content="How long does shipping take?")]
        })

        assert "context" in result
        # Context should not be empty for a clear FAQ question
        assert len(result["context"]) > 0


class TestStateManagement:
    """Tests for state definition and handling."""

    def test_state_has_required_fields(self):
        """GraphState should have all required fields."""
        # Check type hints exist
        assert "messages" in GraphState.__annotations__
        assert "query_category" in GraphState.__annotations__
        assert "context" in GraphState.__annotations__
        assert "resolved" in GraphState.__annotations__
