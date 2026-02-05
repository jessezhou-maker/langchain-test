"""
Evaluation runner for the customer service assistant.

This script:
1. Loads the test dataset
2. Runs each query through the graph
3. Applies all evaluators to score responses
4. Uploads results to LangSmith (if configured)
5. Prints summary statistics

Usage:
    python -m src.evaluation.run_eval

Key concepts:
- Systematic evaluation: Same tests run consistently
- Metrics aggregation: Summary stats across all test cases
- LangSmith integration: Results visible in dashboard
"""

import uuid
from statistics import mean
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from langsmith import Client

from ..graph.workflow import create_workflow
from .dataset import EVALUATION_DATASET
from .evaluators import run_all_evaluators
from ..tools.faq import search_faq, search_products


def run_evaluation():
    """
    Run the full evaluation suite on the test dataset.

    For each test case:
    1. Invoke the graph to get a response
    2. Run all evaluators on the response
    3. Collect and aggregate scores
    4. Print results and upload to LangSmith
    """
    # Load environment variables
    load_dotenv()

    print("=" * 60)
    print("Customer Service Assistant Evaluation")
    print("=" * 60)
    print(f"\nRunning evaluation on {len(EVALUATION_DATASET)} test cases...\n")

    # Create graph without memory (each test is independent)
    graph = create_workflow(with_memory=False)

    # Collect results
    results = []

    for i, test_case in enumerate(EVALUATION_DATASET, 1):
        question = test_case["input"]
        expected_points = test_case["expected_points"]
        expected_category = test_case["category"]
        description = test_case.get("description", "")

        print(f"[{i}/{len(EVALUATION_DATASET)}] {description}")
        print(f"    Question: {question[:50]}...")

        try:
            # Invoke the graph
            result = graph.invoke({"messages": [HumanMessage(content=question)]})

            # Extract response
            response = result["messages"][-1].content if result["messages"] else ""
            actual_category = result.get("query_category", "unknown")
            context = result.get("context", "")

            # Run evaluators
            eval_results = run_all_evaluators(
                response=response,
                question=question,
                expected_points=expected_points,
                context=context
            )

            # Check category accuracy
            category_correct = actual_category == expected_category

            # Store results
            results.append({
                "question": question,
                "response": response,
                "expected_category": expected_category,
                "actual_category": actual_category,
                "category_correct": category_correct,
                "relevance_score": eval_results["relevance"]["score"],
                "completeness_score": eval_results["completeness"]["score"],
                "tone_score": eval_results["tone"]["score"],
                "hallucination_score": eval_results["hallucination"]["score"],
                "has_hallucination": eval_results["hallucination"]["has_hallucination"],
            })

            # Print brief result
            status = "PASS" if (
                eval_results["relevance"]["score"] >= 0.7 and
                eval_results["completeness"]["score"] >= 0.5 and
                not eval_results["hallucination"]["has_hallucination"]
            ) else "WARN"

            print(f"    [{status}] Rel: {eval_results['relevance']['score']:.2f}, "
                  f"Comp: {eval_results['completeness']['score']:.2f}, "
                  f"Tone: {eval_results['tone']['score']:.2f}")

        except Exception as e:
            print(f"    [ERROR] {str(e)[:50]}")
            results.append({
                "question": question,
                "response": "",
                "error": str(e),
                "relevance_score": 0,
                "completeness_score": 0,
                "tone_score": 0,
                "hallucination_score": 0,
                "has_hallucination": False,
                "category_correct": False,
            })

    # Calculate summary statistics
    print("\n" + "=" * 60)
    print("EVALUATION RESULTS SUMMARY")
    print("=" * 60)

    successful = [r for r in results if "error" not in r]

    if successful:
        avg_relevance = mean(r["relevance_score"] for r in successful)
        avg_completeness = mean(r["completeness_score"] for r in successful)
        avg_tone = mean(r["tone_score"] for r in successful)
        avg_hallucination = mean(r["hallucination_score"] for r in successful)
        hallucination_rate = mean(1 if r["has_hallucination"] else 0 for r in successful)
        category_accuracy = mean(1 if r["category_correct"] else 0 for r in successful)

        print(f"\nScores (higher is better, max 1.0):")
        print(f"  - Relevance Score:      {avg_relevance:.2f}")
        print(f"  - Completeness Score:   {avg_completeness:.2f}")
        print(f"  - Tone Score:           {avg_tone:.2f}")
        print(f"  - Hallucination Score:  {avg_hallucination:.2f}")
        print(f"\nOther Metrics:")
        print(f"  - Hallucination Rate:   {hallucination_rate:.2%}")
        print(f"  - Category Accuracy:    {category_accuracy:.2%}")
        print(f"  - Tests Passed:         {len(successful)}/{len(EVALUATION_DATASET)}")

        # Overall pass/fail assessment
        overall_pass = (
            avg_relevance >= 0.7 and
            avg_completeness >= 0.5 and
            avg_tone >= 0.7 and
            hallucination_rate <= 0.1
        )

        print(f"\n{'OVERALL: PASS' if overall_pass else 'OVERALL: NEEDS IMPROVEMENT'}")

    else:
        print("\nNo successful evaluations to summarize.")

    print("\n" + "-" * 60)
    print("View detailed traces in LangSmith dashboard:")
    print("https://smith.langchain.com/")
    print("-" * 60)

    return results


def upload_to_langsmith(results: list[dict], dataset_name: str = "klarna-eval-dataset"):
    """
    Upload evaluation results to LangSmith for visualization.

    Creates or updates a dataset in LangSmith with the test cases,
    allowing you to view results in the LangSmith dashboard.

    Args:
        results: List of evaluation results from run_evaluation()
        dataset_name: Name for the LangSmith dataset
    """
    try:
        client = Client()

        # Create or get dataset
        try:
            dataset = client.create_dataset(
                dataset_name=dataset_name,
                description="Evaluation dataset for Klarna-style AI customer service assistant"
            )
            print(f"\nCreated new dataset: {dataset_name}")
        except Exception:
            # Dataset may already exist
            datasets = list(client.list_datasets(dataset_name=dataset_name))
            if datasets:
                dataset = datasets[0]
                print(f"\nUsing existing dataset: {dataset_name}")
            else:
                raise

        # Add examples to dataset
        for result in results:
            client.create_example(
                dataset_id=dataset.id,
                inputs={"question": result["question"]},
                outputs={"response": result.get("response", "")},
                metadata={
                    "relevance_score": result.get("relevance_score", 0),
                    "completeness_score": result.get("completeness_score", 0),
                    "tone_score": result.get("tone_score", 0),
                    "hallucination_score": result.get("hallucination_score", 0),
                }
            )

        print(f"Uploaded {len(results)} examples to LangSmith")
        print(f"View at: https://smith.langchain.com/datasets")

    except Exception as e:
        print(f"\nNote: Could not upload to LangSmith: {e}")
        print("Results are still available locally.")


if __name__ == "__main__":
    results = run_evaluation()

    # Optionally upload to LangSmith
    try:
        upload_to_langsmith(results)
    except Exception as e:
        print(f"\nSkipped LangSmith upload: {e}")
