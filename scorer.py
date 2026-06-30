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

        return RoutingDecision(
            score=output["score"],
            recommendation=output["recommendation"],
            features=output.get("features", {}),
            latency_ms=latency_ms,
            raw_output=output
        )