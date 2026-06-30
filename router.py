"""
Dynamic Router

Chooses the correct model based on the
Wayfinder complexity score.

This file NEVER knows model details.
"""

from dataclasses import dataclass
import typing
from logger import get_logger

from scorer import RoutingDecision
from config import RouterConfig
from registry import ModelRegistry


@dataclass
class RouteResult:
    score: float
    tier: str
    model_name: str
    model: typing.Any
    explanation: str


class DynamicRouter:

    def __init__(self):

        self.config = RouterConfig()
        self.registry = ModelRegistry()
        self.logger = get_logger(__name__)

    def route(self, decision: RoutingDecision) -> RouteResult:
        # Validate input
        if not decision:
            self.logger.error("Routing decision is None")
            raise ValueError("Routing decision cannot be None")
        
        score = decision.score
        
        # Validate score range
        if not isinstance(score, (int, float)):
            self.logger.error(f"Invalid score type: {type(score)}")
            raise ValueError(f"Score must be a number, got {type(score)}")
        
        if score < 0 or score > 1:
            self.logger.warning(f"Score {score:.2f} is outside expected range [0, 1]")
        
        self.logger.info(f"Routing decision with score: {score:.2f}")

        for tier in self.config.get_tiers():
            if tier.min_score <= score < tier.max_score:
                model = self.registry.get(tier.model)
                
                if model is None:
                    self.logger.error(f"Model '{tier.model}' not found in registry")
                    raise RuntimeError(f"Model '{tier.model}' not found in registry")
                
                if not model.enabled:
                    self.logger.warning(f"Model '{model.name}' is disabled")
                    raise RuntimeError(f"Model '{model.name}' is disabled")
                
                self.logger.info(
                    f"Routed to tier '{tier.name}' -> model '{model.name}' "
                    f"({model.provider})"
                )

                return RouteResult(
                    score=score,
                    tier=tier.name,
                    model_name=model.name,
                    model=model,
                    explanation=(
                        f"Score {score:.2f} "
                        f"matched tier '{tier.name}'"
                    )
                )

        self.logger.error(f"No routing rule matched for score: {score:.2f}")
        raise RuntimeError(
            f"No routing rule matched for score: {score:.2f}"
        )