from litellm import completion
import time
from logger import get_logger


class ModelClient:
    """
    Executes model requests using LiteLLM.

    The router decides *which* model to use.
    This class simply calls it.
    """

    def __init__(self, temperature=0.7):
        self.temperature = temperature
        self.logger = get_logger(__name__)

    def generate(self, model_info, prompt):
        # Validate inputs
        if not model_info:
            self.logger.error("Model info is None")
            raise ValueError("Model info cannot be None")
        
        if not prompt or not isinstance(prompt, str):
            self.logger.error("Invalid prompt provided")
            raise ValueError("Prompt must be a non-empty string")
        
        if not model_info.enabled:
            self.logger.warning(f"Model {model_info.name} is disabled")
            raise ValueError(f"Model {model_info.name} is disabled")

        self.logger.info(
            f"Generating with model: {model_info.name} "
            f"({model_info.provider})"
        )
        
        start = time.time()

        try:
            response = completion(
                model=model_info.litellm_model,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=self.temperature,
            )

            end = time.time()
            latency_ms = (end - start) * 1000
            
            self.logger.info(
                f"Generation completed in {latency_ms:.2f}ms"
            )

            if not response or not response.choices:
                self.logger.error("Empty response from model")
                raise RuntimeError("Empty response from model")

            return response.choices[0].message.content

        except Exception as e:
            self.logger.error(f"Generation failed: {str(e)}")
            raise