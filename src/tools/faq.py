"""
Search tools for FAQ and product retrieval.

These functions perform simple keyword-based search against our mock data.
In a production system, you'd use vector embeddings and a proper search
engine (like Elasticsearch or Pinecone) for semantic matching.

Key concepts:
- Keyword extraction: Breaking user queries into searchable terms
- Scoring: Ranking results by relevance (number of keyword matches)
- Top-K retrieval: Returning only the most relevant results
"""

from ..data.mock_data import FAQ_DATA, PRODUCT_DATA


def _extract_keywords(query: str) -> set[str]:
    """
    Extract searchable keywords from a query string.

    This simple approach:
    1. Converts to lowercase for case-insensitive matching
    2. Splits on whitespace
    3. Filters out common stop words and short words

    Args:
        query: User's question or search query

    Returns:
        Set of keywords for matching
    """
    # Common words to ignore in search
    stop_words = {
        "a", "an", "the", "is", "are", "was", "were", "be", "been",
        "being", "have", "has", "had", "do", "does", "did", "will",
        "would", "could", "should", "may", "might", "can", "i", "me",
        "my", "you", "your", "we", "our", "they", "their", "it", "its",
        "this", "that", "these", "those", "what", "which", "who", "whom",
        "how", "when", "where", "why", "to", "of", "in", "for", "on",
        "with", "at", "by", "from", "about", "into", "through", "during",
        "before", "after", "above", "below", "and", "or", "but", "if",
        "then", "so", "than", "too", "very", "just", "also", "now"
    }

    # Tokenize and filter
    words = query.lower().split()
    keywords = {
        word.strip("?.,!\"'")  # Remove punctuation
        for word in words
        if word not in stop_words and len(word) > 2
    }

    return keywords


def _score_match(item_keywords: list[str], query_keywords: set[str]) -> int:
    """
    Calculate relevance score based on keyword overlap.

    Higher scores = more keyword matches = more relevant.

    Args:
        item_keywords: Keywords associated with a FAQ or product
        query_keywords: Keywords extracted from user's query

    Returns:
        Number of matching keywords (score)
    """
    item_keyword_set = {kw.lower() for kw in item_keywords}
    return len(item_keyword_set & query_keywords)


def search_faq(query: str, top_k: int = 3) -> list[dict]:
    """
    Search the FAQ database for relevant entries.

    Performs keyword matching against FAQ questions, answers, and keywords.
    Returns the top_k most relevant results sorted by score.

    Args:
        query: User's question
        top_k: Maximum number of results to return

    Returns:
        List of FAQ entries, each with 'question' and 'answer'
    """
    query_keywords = _extract_keywords(query)

    if not query_keywords:
        return []

    # Score each FAQ entry
    scored_results = []
    for faq in FAQ_DATA:
        # Combine all searchable text for this FAQ
        all_keywords = faq["keywords"].copy()
        # Also include words from the question itself
        all_keywords.extend(_extract_keywords(faq["question"]))

        score = _score_match(all_keywords, query_keywords)
        if score > 0:
            scored_results.append((score, faq))

    # Sort by score (descending) and take top_k
    scored_results.sort(key=lambda x: x[0], reverse=True)

    return [
        {"question": faq["question"], "answer": faq["answer"]}
        for score, faq in scored_results[:top_k]
    ]


def search_products(query: str, top_k: int = 3) -> list[dict]:
    """
    Search the product catalog for matching items.

    Performs keyword matching against product names, descriptions, and keywords.
    Returns the top_k most relevant products sorted by score.

    Args:
        query: User's product-related question
        top_k: Maximum number of results to return

    Returns:
        List of product entries with full details
    """
    query_keywords = _extract_keywords(query)

    if not query_keywords:
        return []

    # Score each product
    scored_results = []
    for product in PRODUCT_DATA:
        # Combine all searchable text for this product
        all_keywords = product["keywords"].copy()
        all_keywords.extend(_extract_keywords(product["name"]))
        all_keywords.extend(_extract_keywords(product["description"]))

        score = _score_match(all_keywords, query_keywords)
        if score > 0:
            scored_results.append((score, product))

    # Sort by score (descending) and take top_k
    scored_results.sort(key=lambda x: x[0], reverse=True)

    return [product for score, product in scored_results[:top_k]]
