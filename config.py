"""
Loads and validates routing configuration.
This is the only file that reads routing.json.
"""

from dataclasses import dataclass
from pathlib import Path
import json
from logger import get_logger


# -------------------------------
# Represents one routing tier
# -------------------------------

@dataclass
class RoutingTier:
    name: str
    min_score: float
    max_score: float
    model: str


# -------------------------------
# Configuration Loader
# -------------------------------

class RouterConfig:

    def __init__(self, config_file: str = "routing.json"):
        self.logger = get_logger(__name__)
        self.config_file = Path(config_file)

        if not self.config_file.exists():
            self.logger.error(f"Routing config '{config_file}' not found")
            raise FileNotFoundError(
                f"Routing config '{config_file}' not found."
            )

        self.tiers = self._load()

    def _load(self):
        try:
            with open(self.config_file, "r") as file:
                data = json.load(file)

            if "tiers" not in data:
                self.logger.error("Invalid config: missing 'tiers' key")
                raise ValueError("Invalid config: missing 'tiers' key")

            tiers = []

            for item in data["tiers"]:
                try:
                    tier = RoutingTier(
                        name=item["name"],
                        min_score=item["min_score"],
                        max_score=item["max_score"],
                        model=item["model"],
                    )
                    tiers.append(tier)
                except KeyError as e:
                    self.logger.error(f"Invalid tier configuration: missing key {e}")
                    raise ValueError(f"Invalid tier configuration: missing key {e}")

            self.logger.info(f"Loaded {len(tiers)} routing tiers")
            return tiers

        except json.JSONDecodeError as e:
            self.logger.error(f"Invalid JSON in config file: {e}")
            raise ValueError(f"Invalid JSON in config file: {e}")

    def get_tiers(self):
        return self.tiers