"""
Mock data for the Klarna-style AI assistant.

This module contains FAQ entries and product information that the assistant
uses to answer customer queries. In a real system, this would connect to
a database or knowledge management system.
"""

# FAQ Data - Organized by category for easy retrieval
# Each entry has:
#   - question: The FAQ question
#   - answer: The official answer
#   - keywords: Words used for search matching
#   - category: Helps with routing and filtering

FAQ_DATA = [
    # Returns and Refunds
    {
        "question": "How do I return an item?",
        "answer": "You can return items within 14 days of delivery. Items must be in original packaging and unused condition. To start a return, go to your order history, select the item, and click 'Start Return'. You'll receive a prepaid shipping label via email. Once we receive your return, refunds are processed within 3-5 business days.",
        "keywords": ["return", "send back", "refund", "exchange", "packaging"],
        "category": "returns"
    },
    {
        "question": "How long does a refund take?",
        "answer": "Once we receive your returned item, refunds are processed within 3-5 business days. The refund will be credited to your original payment method. Credit card refunds may take an additional 5-10 days to appear on your statement depending on your bank.",
        "keywords": ["refund", "money back", "how long", "when", "credit"],
        "category": "returns"
    },
    {
        "question": "Can I exchange an item instead of returning it?",
        "answer": "Yes! You can exchange items for a different size or color. Start the return process and select 'Exchange' instead of 'Refund'. We'll ship the new item once your return is on its way back to us.",
        "keywords": ["exchange", "swap", "different size", "different color", "replace"],
        "category": "returns"
    },

    # Payment Methods
    {
        "question": "What payment methods do you accept?",
        "answer": "We accept credit cards (Visa, Mastercard, American Express), debit cards, PayPal, Apple Pay, Google Pay, and our 'Pay Later' option which lets you split purchases into 4 interest-free payments over 6 weeks.",
        "keywords": ["payment", "pay", "credit card", "debit", "paypal", "apple pay", "pay later"],
        "category": "payments"
    },
    {
        "question": "How does Pay Later work?",
        "answer": "Pay Later lets you split your purchase into 4 equal, interest-free payments. The first payment is due at checkout, then payments are automatically charged every 2 weeks. There's no interest or fees if you pay on time. Late payments may incur a $7 fee.",
        "keywords": ["pay later", "installments", "split payment", "interest free", "4 payments"],
        "category": "payments"
    },
    {
        "question": "Why was my payment declined?",
        "answer": "Payments can be declined for several reasons: insufficient funds, incorrect card details, expired card, or your bank blocking the transaction. Please verify your card details, ensure sufficient funds, and try again. If issues persist, contact your bank or try a different payment method.",
        "keywords": ["declined", "rejected", "payment failed", "card not working", "error"],
        "category": "payments"
    },

    # Account Management
    {
        "question": "How do I reset my password?",
        "answer": "Click 'Forgot Password' on the login page and enter your email. You'll receive a reset link within 5 minutes. The link expires after 24 hours. If you don't receive the email, check your spam folder or contact support.",
        "keywords": ["password", "reset", "forgot", "login", "can't sign in"],
        "category": "account"
    },
    {
        "question": "How do I update my shipping address?",
        "answer": "Go to Account Settings > Addresses to add or edit your shipping addresses. You can set a default address and add multiple addresses. For pending orders, you may be able to change the address before shipping - check your order details.",
        "keywords": ["address", "shipping", "delivery", "update", "change address"],
        "category": "account"
    },
    {
        "question": "How do I delete my account?",
        "answer": "To delete your account, go to Account Settings > Privacy > Delete Account. You'll need to confirm via email. Note that account deletion is permanent and you'll lose your order history and saved preferences. Any pending orders will still be fulfilled.",
        "keywords": ["delete account", "close account", "remove account", "cancel account"],
        "category": "account"
    },

    # Orders and Shipping
    {
        "question": "Where is my order?",
        "answer": "Track your order in 'Order History' using the tracking number provided. Standard shipping takes 5-7 business days, express is 2-3 days. If your order shows 'Delivered' but you haven't received it, check with neighbors or your building's package room, then contact us.",
        "keywords": ["track", "where", "order", "shipping", "delivery", "status"],
        "category": "orders"
    },
    {
        "question": "Can I cancel my order?",
        "answer": "You can cancel orders within 1 hour of placing them if they haven't entered processing. Go to Order History and click 'Cancel Order'. If the cancel button isn't available, the order is already being prepared and cannot be cancelled - you can refuse delivery or return it instead.",
        "keywords": ["cancel", "stop order", "don't want", "cancel order"],
        "category": "orders"
    },
    {
        "question": "Do you offer express shipping?",
        "answer": "Yes! Express shipping (2-3 business days) is available for $12.99. For orders over $100, express shipping is discounted to $7.99. Same-day delivery is available in select metro areas for $19.99 on orders placed before 12pm.",
        "keywords": ["express", "fast shipping", "quick delivery", "same day", "expedited"],
        "category": "orders"
    },
]


# Product Data - Sample product catalog
# Each product has:
#   - id: Unique identifier
#   - name: Product name
#   - category: Product category
#   - price: Current price
#   - description: Product details
#   - in_stock: Availability status

PRODUCT_DATA = [
    {
        "id": "PROD001",
        "name": "Classic White Sneakers",
        "category": "footwear",
        "price": 89.99,
        "description": "Timeless white leather sneakers with cushioned insole. Available in sizes 6-13. Features breathable mesh lining and durable rubber sole.",
        "in_stock": True,
        "keywords": ["sneakers", "shoes", "white", "classic", "footwear"]
    },
    {
        "id": "PROD002",
        "name": "Premium Wireless Headphones",
        "category": "electronics",
        "price": 199.99,
        "description": "Over-ear wireless headphones with active noise cancellation, 30-hour battery life, and premium sound quality. Includes carrying case and audio cable.",
        "in_stock": True,
        "keywords": ["headphones", "wireless", "audio", "noise cancelling", "electronics"]
    },
    {
        "id": "PROD003",
        "name": "Organic Cotton T-Shirt",
        "category": "clothing",
        "price": 34.99,
        "description": "Soft organic cotton t-shirt in multiple colors. Sustainable and ethically made. Available in XS-XXL.",
        "in_stock": True,
        "keywords": ["tshirt", "shirt", "cotton", "organic", "clothing"]
    },
    {
        "id": "PROD004",
        "name": "Smart Fitness Watch",
        "category": "electronics",
        "price": 249.99,
        "description": "Track your fitness goals with heart rate monitoring, GPS, sleep tracking, and 7-day battery life. Water resistant to 50m.",
        "in_stock": False,
        "keywords": ["watch", "fitness", "smart", "tracker", "electronics"]
    },
    {
        "id": "PROD005",
        "name": "Leather Crossbody Bag",
        "category": "accessories",
        "price": 129.99,
        "description": "Genuine leather crossbody bag with adjustable strap. Multiple compartments for organization. Available in black and brown.",
        "in_stock": True,
        "keywords": ["bag", "leather", "crossbody", "purse", "accessories"]
    },
]
