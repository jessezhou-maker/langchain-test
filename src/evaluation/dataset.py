"""
Evaluation dataset for the customer service assistant.

This module contains test cases for evaluating the AI assistant's performance.
Each test case includes:
- input: The customer's question
- expected_points: Key information that should appear in the response
- category: The expected query classification

Key concepts:
- Ground truth: Expected behavior for evaluation
- Test coverage: Spanning different query types and edge cases
- Evaluation criteria: What makes a "good" response
"""

# Evaluation dataset with diverse test cases
# Each entry tests a specific capability or edge case

EVALUATION_DATASET = [
    # FAQ - Returns and Refunds
    {
        "input": "How do I return an item?",
        "expected_points": ["14 days", "original packaging", "refund", "prepaid", "shipping label"],
        "category": "faq",
        "description": "Basic return policy question"
    },
    {
        "input": "I want my money back. How long will it take?",
        "expected_points": ["3-5 business days", "refund", "original payment"],
        "category": "faq",
        "description": "Refund timeline question"
    },
    {
        "input": "Can I get a different size instead of a refund?",
        "expected_points": ["exchange", "different size", "return"],
        "category": "faq",
        "description": "Exchange vs refund question"
    },

    # FAQ - Payments
    {
        "input": "What payment methods do you accept?",
        "expected_points": ["credit card", "debit", "PayPal", "Pay Later"],
        "category": "faq",
        "description": "Payment methods overview"
    },
    {
        "input": "Can I pay in installments?",
        "expected_points": ["Pay Later", "4", "interest-free", "payments"],
        "category": "faq",
        "description": "Installment payment question"
    },
    {
        "input": "My payment was declined, what should I do?",
        "expected_points": ["verify", "card details", "funds", "bank", "try again"],
        "category": "faq",
        "description": "Payment troubleshooting"
    },

    # FAQ - Account
    {
        "input": "I forgot my password",
        "expected_points": ["reset", "email", "link"],
        "category": "faq",
        "description": "Password reset request"
    },
    {
        "input": "How can I change my delivery address?",
        "expected_points": ["Account Settings", "Addresses", "shipping"],
        "category": "faq",
        "description": "Address update question"
    },

    # FAQ - Orders
    {
        "input": "Where is my order?",
        "expected_points": ["track", "Order History", "tracking number"],
        "category": "faq",
        "description": "Order tracking question"
    },
    {
        "input": "Can I cancel my order?",
        "expected_points": ["cancel", "1 hour", "processing"],
        "category": "faq",
        "description": "Order cancellation question"
    },
    {
        "input": "Do you have fast shipping options?",
        "expected_points": ["express", "2-3", "days", "same-day"],
        "category": "faq",
        "description": "Express shipping inquiry"
    },

    # Product Inquiries
    {
        "input": "Tell me about your wireless headphones",
        "expected_points": ["headphones", "noise cancellation", "battery", "199.99"],
        "category": "product",
        "description": "Product information request"
    },
    {
        "input": "How much are the white sneakers?",
        "expected_points": ["89.99", "sneakers", "white"],
        "category": "product",
        "description": "Product price question"
    },
    {
        "input": "Is the fitness watch in stock?",
        "expected_points": ["fitness", "watch", "Out of Stock"],
        "category": "product",
        "description": "Product availability check"
    },

    # General / Edge Cases
    {
        "input": "Hello!",
        "expected_points": ["help", "assist"],
        "category": "general",
        "description": "Greeting - should acknowledge and offer help"
    },
    {
        "input": "Thanks for your help!",
        "expected_points": ["welcome", "help"],
        "category": "general",
        "description": "Thank you - should acknowledge gracefully"
    },
]


def get_dataset_for_langsmith() -> list[dict]:
    """
    Format the dataset for LangSmith evaluation.

    Converts our test cases to the format expected by LangSmith's
    evaluate() function.

    Returns:
        List of dicts with 'inputs' and 'reference' keys
    """
    return [
        {
            "inputs": {"question": case["input"]},
            "reference": {
                "expected_points": case["expected_points"],
                "category": case["category"],
            }
        }
        for case in EVALUATION_DATASET
    ]
