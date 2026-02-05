"""
Custom evaluators for the customer service assistant.

Evaluators are functions that score AI responses against various criteria.
LangSmith runs these after each test case to generate metrics.

Types of evaluators:
1. LLM-based: Use Claude to assess quality (subjective criteria)
2. Rule-based: Programmatic checks (objective criteria)

Key concepts:
- Evaluation criteria: What makes a response "good"
- Scoring: Typically 0-1 for normalized comparison
- Explanations: Why the score was given (for debugging)
"""

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage

# Use a smaller/cheaper model for evaluation to reduce costs
eval_llm = ChatAnthropic(model="claude-sonnet-4-20250514", temperature=0)


def relevance_evaluator(response: str, question: str) -> dict:
    """
    Evaluate whether the response addresses the question.

    Uses Claude to assess if the response is relevant and on-topic.
    This catches responses that might be fluent but miss the point.

    Args:
        response: The AI assistant's response
        question: The original customer question

    Returns:
        dict with 'score' (0-1) and 'explanation'
    """
    prompt = f"""Evaluate if this customer service response adequately addresses the question.

Question: {question}

Response: {response}

Score from 0 to 1:
- 1.0: Directly and fully addresses the question
- 0.7-0.9: Addresses the question but may be incomplete or slightly off-topic
- 0.4-0.6: Partially addresses the question
- 0.1-0.3: Barely related to the question
- 0.0: Completely irrelevant

Respond in this exact format:
SCORE: [number]
EXPLANATION: [brief explanation]"""

    result = eval_llm.invoke([HumanMessage(content=prompt)])

    # Parse the response
    lines = result.content.strip().split("\n")
    score = 0.5  # default
    explanation = "Unable to parse evaluation"

    for line in lines:
        if line.startswith("SCORE:"):
            try:
                score = float(line.replace("SCORE:", "").strip())
                score = max(0, min(1, score))  # Clamp to [0, 1]
            except ValueError:
                pass
        elif line.startswith("EXPLANATION:"):
            explanation = line.replace("EXPLANATION:", "").strip()

    return {"score": score, "explanation": explanation}


def completeness_evaluator(response: str, expected_points: list[str]) -> dict:
    """
    Evaluate if the response covers expected key points.

    This is a rule-based evaluator that checks for presence of
    expected information. Useful for factual accuracy.

    Args:
        response: The AI assistant's response
        expected_points: List of keywords/phrases that should appear

    Returns:
        dict with 'score' (0-1), 'found_points', and 'missing_points'
    """
    response_lower = response.lower()

    found = []
    missing = []

    for point in expected_points:
        # Check if the point (or a close variant) appears in response
        if point.lower() in response_lower:
            found.append(point)
        else:
            missing.append(point)

    # Score is the percentage of expected points found
    score = len(found) / len(expected_points) if expected_points else 1.0

    return {
        "score": score,
        "found_points": found,
        "missing_points": missing,
        "explanation": f"Found {len(found)}/{len(expected_points)} expected points"
    }


def tone_evaluator(response: str) -> dict:
    """
    Evaluate the tone and professionalism of the response.

    Uses Claude to assess if the response is appropriately:
    - Professional
    - Friendly
    - Helpful
    - Appropriate length

    Args:
        response: The AI assistant's response

    Returns:
        dict with 'score' (0-1) and 'explanation'
    """
    prompt = f"""Evaluate the tone and professionalism of this customer service response.

Response: {response}

Consider:
- Is it professional but friendly?
- Is it helpful and solution-oriented?
- Is the length appropriate (not too short, not rambling)?
- Does it avoid being condescending or overly casual?

Score from 0 to 1:
- 1.0: Excellent tone - professional, helpful, appropriately warm
- 0.7-0.9: Good tone with minor issues
- 0.4-0.6: Acceptable but could improve
- 0.1-0.3: Poor tone - too casual, cold, or inappropriate
- 0.0: Completely inappropriate tone

Respond in this exact format:
SCORE: [number]
EXPLANATION: [brief explanation]"""

    result = eval_llm.invoke([HumanMessage(content=prompt)])

    # Parse the response
    lines = result.content.strip().split("\n")
    score = 0.5
    explanation = "Unable to parse evaluation"

    for line in lines:
        if line.startswith("SCORE:"):
            try:
                score = float(line.replace("SCORE:", "").strip())
                score = max(0, min(1, score))
            except ValueError:
                pass
        elif line.startswith("EXPLANATION:"):
            explanation = line.replace("EXPLANATION:", "").strip()

    return {"score": score, "explanation": explanation}


def hallucination_evaluator(response: str, context: str, question: str) -> dict:
    """
    Check if the response contains information not in the provided context.

    This evaluator detects "hallucinations" - made-up facts that weren't
    in the knowledge base. Critical for customer service where accuracy matters.

    Args:
        response: The AI assistant's response
        context: The retrieved context that was provided to the LLM
        question: The original question

    Returns:
        dict with 'score' (0-1), 'has_hallucination', and 'explanation'
    """
    prompt = f"""Analyze if this customer service response contains any information NOT supported by the provided context.

Question: {question}

Context provided to the assistant:
{context if context else "(No specific context provided)"}

Response given:
{response}

Look for:
- Specific numbers, dates, or prices not in the context
- Policies or procedures not mentioned in the context
- Product details not in the context
- Made-up contact information or URLs

Note: General helpful phrases and common courtesy are acceptable even if not in context.

Respond in this exact format:
HALLUCINATION_DETECTED: [yes/no]
SCORE: [1.0 if no hallucination, 0.0-0.5 if hallucination detected]
EXPLANATION: [what was hallucinated, if anything]"""

    result = eval_llm.invoke([HumanMessage(content=prompt)])

    # Parse the response
    lines = result.content.strip().split("\n")
    score = 1.0
    has_hallucination = False
    explanation = "No hallucinations detected"

    for line in lines:
        if line.startswith("HALLUCINATION_DETECTED:"):
            has_hallucination = "yes" in line.lower()
        elif line.startswith("SCORE:"):
            try:
                score = float(line.replace("SCORE:", "").strip())
                score = max(0, min(1, score))
            except ValueError:
                pass
        elif line.startswith("EXPLANATION:"):
            explanation = line.replace("EXPLANATION:", "").strip()

    return {
        "score": score,
        "has_hallucination": has_hallucination,
        "explanation": explanation
    }


def run_all_evaluators(
    response: str,
    question: str,
    expected_points: list[str],
    context: str = ""
) -> dict:
    """
    Run all evaluators and return combined results.

    Convenience function that runs the full evaluation suite.

    Args:
        response: The AI assistant's response
        question: The original customer question
        expected_points: Key points that should be in the response
        context: Retrieved context (if available)

    Returns:
        dict with all evaluation results
    """
    return {
        "relevance": relevance_evaluator(response, question),
        "completeness": completeness_evaluator(response, expected_points),
        "tone": tone_evaluator(response),
        "hallucination": hallucination_evaluator(response, context, question)
    }
