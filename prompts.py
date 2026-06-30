"""
Prompts Module

Handles loading and batch processing of test prompts.
"""

from pathlib import Path
from typing import List, Dict, Any
import json
from dataclasses import dataclass, field


@dataclass
class PromptResult:
    """Stores results from processing a single prompt."""
    prompt: str
    score: float
    tier: str
    model: str
    provider: str
    explanation: str
    latency_ms: float
    success: bool
    error: str = None
    response: str = None


@dataclass
class BatchSummary:
    """Summary statistics for batch processing."""
    total_prompts: int
    successful: int
    failed: int
    tier_distribution: Dict[str, int] = field(default_factory=dict)
    model_distribution: Dict[str, int] = field(default_factory=dict)
    average_latency_ms: float = 0.0
    total_latency_ms: float = 0.0


class PromptLoader:
    """Loads prompts from JSON files."""

    def __init__(self, prompts_file: str = "prompts/sample_prompts.json"):
        self.prompts_file = Path(prompts_file)

    def load(self) -> List[str]:
        """Load prompts from JSON file."""
        if not self.prompts_file.exists():
            raise FileNotFoundError(
                f"Prompts file '{self.prompts_file}' not found."
            )

        with open(self.prompts_file, "r") as f:
            prompts = json.load(f)

        if not isinstance(prompts, list):
            raise ValueError(
                f"Prompts file must contain a JSON array of strings."
            )

        return prompts


class BatchProcessor:
    """Processes multiple prompts and aggregates results."""

    def __init__(self, scorer, router, client):
        self.scorer = scorer
        self.router = router
        self.client = client
        self.results: List[PromptResult] = []

    def process_prompt(self, prompt: str) -> PromptResult:
        """Process a single prompt and return the result."""
        try:
            # Score the prompt
            decision = self.scorer.score(prompt)

            # Route to appropriate model
            route = self.router.route(decision)

            # Generate response
            response = self.client.generate(route.model, prompt)

            return PromptResult(
                prompt=prompt,
                score=route.score,
                tier=route.tier,
                model=route.model.name,
                provider=route.model.provider,
                explanation=route.explanation,
                latency_ms=decision.latency_ms,
                success=True,
                response=response
            )

        except Exception as e:
            return PromptResult(
                prompt=prompt,
                score=0.0,
                tier="unknown",
                model="unknown",
                provider="unknown",
                explanation="",
                latency_ms=0.0,
                success=False,
                error=str(e)
            )

    def process_batch(self, prompts: List[str]) -> List[PromptResult]:
        """Process a batch of prompts."""
        self.results = []
        for prompt in prompts:
            result = self.process_prompt(prompt)
            self.results.append(result)
        return self.results

    def generate_summary(self) -> BatchSummary:
        """Generate summary statistics from results."""
        if not self.results:
            return BatchSummary(
                total_prompts=0,
                successful=0,
                failed=0
            )

        successful = [r for r in self.results if r.success]
        failed = [r for r in self.results if not r.success]

        tier_dist = {}
        model_dist = {}
        total_latency = 0.0

        for result in successful:
            tier_dist[result.tier] = tier_dist.get(result.tier, 0) + 1
            model_dist[result.model] = model_dist.get(result.model, 0) + 1
            total_latency += result.latency_ms

        avg_latency = total_latency / len(successful) if successful else 0.0

        return BatchSummary(
            total_prompts=len(self.results),
            successful=len(successful),
            failed=len(failed),
            tier_distribution=tier_dist,
            model_distribution=model_dist,
            average_latency_ms=avg_latency,
            total_latency_ms=total_latency
        )

    def print_results(self):
        """Print detailed results for each prompt."""
        for i, result in enumerate(self.results, 1):
            print(f"\n--- Prompt {i}: {result.prompt[:50]}{'...' if len(result.prompt) > 50 else ''} ---")
            if result.success:
                print(f"Score: {result.score:.2f}")
                print(f"Tier: {result.tier}")
                print(f"Model: {result.model} ({result.provider})")
                print(f"Explanation: {result.explanation}")
                print(f"Latency: {result.latency_ms:.2f}ms")
                print(f"Response: {result.response[:100]}{'...' if len(result.response) > 100 else ''}")
            else:
                print(f"ERROR: {result.error}")

    def print_summary(self):
        """Print summary statistics."""
        summary = self.generate_summary()
        print("\n" + "="*50)
        print("BATCH PROCESSING SUMMARY")
        print("="*50)
        print(f"Total Prompts: {summary.total_prompts}")
        print(f"Successful: {summary.successful}")
        print(f"Failed: {summary.failed}")
        print(f"Average Latency: {summary.average_latency_ms:.2f}ms")
        print(f"Total Latency: {summary.total_latency_ms:.2f}ms")

        if summary.tier_distribution:
            print("\nTier Distribution:")
            for tier, count in summary.tier_distribution.items():
                print(f"  {tier}: {count}")

        if summary.model_distribution:
            print("\nModel Distribution:")
            for model, count in summary.model_distribution.items():
                print(f"  {model}: {count}")

        print("="*50)


def load_sample_prompts() -> List[str]:
    """Convenience function to load sample prompts."""
    loader = PromptLoader()
    return loader.load()
