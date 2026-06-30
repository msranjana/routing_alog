"""
Model Registry

Loads every available model from models.json.

The router never hardcodes model information.
"""

from dataclasses import dataclass
from pathlib import Path
import json
from logger import get_logger


@dataclass
class ModelInfo:
    name: str
    provider: str
    litellm_model: str
    context: int
    latency: str
    cost: str
    enabled: bool


class ModelRegistry:

    def __init__(self, file="models.json"):
        self.logger = get_logger(__name__)
        self.file = Path(file)

        if not self.file.exists():
            self.logger.error(f"Models file '{file}' not found")
            raise FileNotFoundError(file)

        self.models = self._load_models()

    def _load_models(self):
        try:
            with open(self.file, "r") as f:
                data = json.load(f)

            if "models" not in data:
                self.logger.error("Invalid models file: missing 'models' key")
                raise ValueError("Invalid models file: missing 'models' key")

            registry = {}

            for item in data["models"]:
                try:
                    model = ModelInfo(
                        name=item["name"],
                        provider=item["provider"],
                        litellm_model=item["litellm_model"],
                        context=item["context"],
                        latency=item["latency"],
                        cost=item["cost"],
                        enabled=item["enabled"]
                    )
                    registry[model.name] = model
                except KeyError as e:
                    self.logger.error(f"Invalid model configuration: missing key {e}")
                    raise ValueError(f"Invalid model configuration: missing key {e}")

            self.logger.info(f"Loaded {len(registry)} models")
            return registry

        except json.JSONDecodeError as e:
            self.logger.error(f"Invalid JSON in models file: {e}")
            raise ValueError(f"Invalid JSON in models file: {e}")

    def get(self, model_name):
        model = self.models.get(model_name)
        if model is None:
            self.logger.warning(f"Model '{model_name}' not found in registry")
        return model

    def all_models(self):

        return list(self.models.values())

    def enabled_models(self):

        return [
            model
            for model in self.models.values()
            if model.enabled
        ]