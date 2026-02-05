# Klarna-Style AI Customer Service Assistant

A LangGraph + LangSmith powered customer service AI assistant using Anthropic Claude, demonstrating how AI can reduce query resolution times.

## Overview

This demo replicates Klarna's approach to AI-powered customer service:
- **LangGraph**: Stateful conversation flow with routing and memory
- **LangSmith**: Tracing, monitoring, and evaluation of AI responses
- **Anthropic Claude**: LLM powering the assistant

Klarna reported their AI assistant handles 2/3 of customer chats (equivalent work of 700 agents) and reduced resolution time from 11 minutes to 2 minutes.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        CLI Interface                         │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    LangGraph Workflow                        │
│  ┌──────────┐    ┌──────────┐    ┌──────────────┐          │
│  │  Router  │───▶│  Agent   │───▶│   Response   │          │
│  │  Node    │    │  Node    │    │   Generator  │          │
│  └──────────┘    └──────────┘    └──────────────┘          │
│       │                │                                     │
│       ▼                ▼                                     │
│  ┌──────────────────────────────────────────────┐           │
│  │              Shared State                     │           │
│  │  (conversation history, context, category)   │           │
│  └──────────────────────────────────────────────┘           │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                      LangSmith                               │
│            (Tracing, Monitoring, Evaluation)                 │
└─────────────────────────────────────────────────────────────┘
```

## Quick Start

### 1. Install Dependencies

```bash
# Using pip
pip install -e .

# Or with dev dependencies for testing
pip install -e ".[dev]"
```

### 2. Configure Environment

Copy the example environment file and add your API keys:

```bash
cp .env.example .env
```

Edit `.env` with your keys:
```
ANTHROPIC_API_KEY=your-anthropic-api-key
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=your-langsmith-api-key
LANGCHAIN_PROJECT=klarna-demo
```

### 3. Run the Assistant

```bash
python -m src.main
```

### 4. Test Queries

Try these example queries:
- "How do I return an item?" → FAQ response about return policy
- "What payment methods do you accept?" → FAQ response about payments
- "Tell me about the wireless headphones" → Product information
- "Can I pay in installments?" → FAQ about Pay Later

### 5. View Traces in LangSmith

Visit [smith.langchain.com](https://smith.langchain.com) to see:
- Full conversation traces
- Node-level execution details
- Token usage and latency metrics

## Project Structure

```
langchain/
├── pyproject.toml          # Dependencies and project config
├── .env.example            # Environment variable template
├── README.md               # This file
├── src/
│   ├── __init__.py
│   ├── main.py             # CLI entry point
│   ├── graph/
│   │   ├── __init__.py
│   │   ├── state.py        # LangGraph state definition
│   │   ├── nodes.py        # Graph nodes (router, agent, response)
│   │   └── workflow.py     # LangGraph workflow construction
│   ├── tools/
│   │   ├── __init__.py
│   │   └── faq.py          # FAQ and product retrieval
│   ├── data/
│   │   ├── __init__.py
│   │   └── mock_data.py    # Mock FAQ and product data
│   └── evaluation/
│       ├── __init__.py
│       ├── dataset.py      # Test dataset
│       ├── evaluators.py   # Custom evaluation criteria
│       └── run_eval.py     # Evaluation runner
└── tests/
    └── test_graph.py       # Unit and integration tests
```

## Running Evaluations

The evaluation system tests the assistant against a dataset of customer queries:

```bash
python -m src.evaluation.run_eval
```

This runs 16 test cases and scores responses on:
- **Relevance**: Does the response address the question?
- **Completeness**: Are expected key points covered?
- **Tone**: Is the response professional and helpful?
- **Hallucination**: Does it only use provided information?

Example output:
```
Running evaluation on 16 test cases...

[1/16] Basic return policy question
    Question: How do I return an item?...
    [PASS] Rel: 0.95, Comp: 0.80, Tone: 0.90

...

EVALUATION RESULTS SUMMARY
==========================
Scores (higher is better, max 1.0):
  - Relevance Score:      0.92
  - Completeness Score:   0.85
  - Tone Score:           0.95
  - Hallucination Score:  0.98

Other Metrics:
  - Hallucination Rate:   2%
  - Category Accuracy:    94%
  - Tests Passed:         16/16

OVERALL: PASS
```

## Running Tests

```bash
# Run all tests
pytest tests/

# Run with verbose output
pytest tests/ -v

# Run specific test class
pytest tests/test_graph.py::TestSearchTools -v
```

## Key Concepts

### LangGraph

LangGraph provides graph-based workflow orchestration:

- **StateGraph**: Container for the workflow, parameterized by a state type
- **Nodes**: Functions that process state and return updates
- **Edges**: Connections between nodes defining flow
- **Checkpointing**: Saves conversation state for multi-turn memory

Unlike simple chains, LangGraph supports cycles, conditionals, and complex routing.

### LangSmith

LangSmith provides observability and evaluation:

- **Tracing**: Automatic logging of all LLM calls and node executions
- **Evaluation**: Run automated tests with custom scoring criteria
- **Monitoring**: Production observability dashboards

### The Workflow

1. **Router Node**: Classifies the query (FAQ, product, or general)
2. **Agent Node**: Retrieves relevant context from knowledge base
3. **Response Node**: Generates helpful response using Claude

## Customization

### Adding FAQ Entries

Edit `src/data/mock_data.py` to add new FAQ entries:

```python
FAQ_DATA.append({
    "question": "Your question here",
    "answer": "Your answer here",
    "keywords": ["keyword1", "keyword2"],
    "category": "category_name"
})
```

### Adding Products

Add products to `PRODUCT_DATA` in the same file:

```python
PRODUCT_DATA.append({
    "id": "PROD006",
    "name": "Product Name",
    "category": "category",
    "price": 99.99,
    "description": "Product description",
    "in_stock": True,
    "keywords": ["keyword1", "keyword2"]
})
```

### Modifying Evaluators

Custom evaluators can be added in `src/evaluation/evaluators.py`. Each evaluator should return a dict with at least a `score` key (0-1).

## Environment Variables

| Variable | Description |
|----------|-------------|
| `ANTHROPIC_API_KEY` | Your Anthropic API key for Claude |
| `LANGCHAIN_TRACING_V2` | Set to `true` to enable LangSmith tracing |
| `LANGCHAIN_API_KEY` | Your LangSmith API key |
| `LANGCHAIN_PROJECT` | Project name in LangSmith (default: klarna-demo) |

## Future Enhancements

Not implemented in this demo:
- Human escalation routing
- Order lookup with real database
- Sentiment analysis
- Multi-language support
- Real-time streaming responses
