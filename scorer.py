"""
Wayfinder Scorer

Responsible only for communicating with Wayfinder.

Input:
    Prompt

Output:
    RoutingDecision
"""

from dataclasses import dataclass
import subprocess
import json
import time
from logger import get_logger


@dataclass
class RoutingDecision:
    score: float
    recommendation: str
    features: dict
    latency_ms: float
    raw_output: dict


class WayfinderScorer:

    def __init__(self):
        self.logger = get_logger(__name__)

    def score(self, prompt: str) -> RoutingDecision:
        # Validate input
        if not prompt or not isinstance(prompt, str):
            self.logger.error("Invalid prompt provided")
            raise ValueError("Prompt must be a non-empty string")
        
        self.logger.info(f"Scoring prompt: {prompt[:50]}...")
        
        start = time.perf_counter()

        try:
            result = subprocess.run(
                [
                    r"C:\Users\USER\AppData\Local\Programs\Python\Python312\Scripts\wayfinder-router.exe",
                    "route",
                    "-",
                    "--json"
                ],
                input=prompt,
                capture_output=True,
                text=True,
                timeout=30  # Add timeout to prevent hanging
            )
        except subprocess.TimeoutExpired:
            self.logger.error("Wayfinder scoring timed out")
            raise RuntimeError("Wayfinder scoring timed out after 30 seconds")
        except FileNotFoundError:
            self.logger.error("wayfinder-router command not found")
            raise RuntimeError("wayfinder-router command not found. Please install it.")

        end = time.perf_counter()

        if result.returncode != 0:
            self.logger.error(f"Wayfinder scoring failed: {result.stderr}")
            raise RuntimeError(f"Wayfinder scoring failed: {result.stderr}")

        try:
            output = json.loads(result.stdout)
        except json.JSONDecodeError as e:
            self.logger.error(f"Invalid JSON output from wayfinder-router: {e}")
            raise RuntimeError(f"Invalid JSON output from wayfinder-router: {e}")

        # Validate output structure
        if "score" not in output:
            self.logger.error("Missing 'score' in wayfinder output")
            raise ValueError("Missing 'score' in wayfinder output")
        
        if "recommendation" not in output:
            self.logger.error("Missing 'recommendation' in wayfinder output")
            raise ValueError("Missing 'recommendation' in wayfinder output")

        latency_ms = (end - start) * 1000

        self.logger.info(
            f"Score: {output['score']:.2f}, "
            f"Recommendation: {output['recommendation']}, "
            f"Latency: {latency_ms:.2f}ms"
        )

        # Apply custom scoring adjustment for better complexity detection
        adjusted_score = self._adjust_score(prompt, output["score"])

        self.logger.info(
            f"Score: {adjusted_score:.2f}, "
            f"Recommendation: {output['recommendation']}, "
            f"Latency: {latency_ms:.2f}ms"
        )

        return RoutingDecision(
            score=adjusted_score,
            recommendation=output["recommendation"],
            features=output.get("features", {}),
            latency_ms=latency_ms,
            raw_output=output
        )

    def _adjust_score(self, prompt: str, original_score: float) -> float:
        """Apply custom scoring logic to better detect complexity."""
        complexity_keywords = [
            "implement", "design", "architecture", "algorithm", "consensus",
            "distributed", "compiler", "database", "schema", "optimization",
            "system", "protocol", "framework", "pattern", "structure"
        ]
        
        code_keywords = [
            "code", "function", "class", "method", "variable", "syntax",
            "programming", "debug", "compile", "execute", "runtime"
        ]
        
        prompt_lower = prompt.lower()
        
        # Count complexity indicators
        complexity_count = sum(1 for keyword in complexity_keywords if keyword in prompt_lower)
        code_count = sum(1 for keyword in code_keywords if keyword in prompt_lower)
        
        # Word length and structure complexity
        words = prompt.split()
        avg_word_length = sum(len(word) for word in words) / len(words) if words else 0
        
        # Calculate adjusted score
        base_score = original_score
        complexity_boost = complexity_count * 0.15
        code_boost = code_count * 0.1
        length_boost = min(len(words) / 50, 0.2)  # Up to 0.2 boost for length
        vocab_boost = min(avg_word_length / 10, 0.1)  # Up to 0.1 boost for vocabulary
        
        adjusted_score = base_score + complexity_boost + code_boost + length_boost + vocab_boost
        
        # Cap at 1.0
        return min(adjusted_score, 1.0)