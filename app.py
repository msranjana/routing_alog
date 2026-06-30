from scorer import WayfinderScorer
from router import DynamicRouter
from model_client import ModelClient
from prompts import PromptLoader, BatchProcessor
from logger import setup_logging, get_logger
from dotenv import load_dotenv
import os

# Load environment variables from .env file
load_dotenv()


def main():
    # Setup logging
    setup_logging(log_level="INFO", log_file="logs/app.log")
    logger = get_logger(__name__)
    
    logger.info("Starting Wayfinder Router Lab")
    
    mode = input("Mode (single/batch): ").strip().lower()
    
    if mode == "batch":
        logger.info("Running in batch mode")
        run_batch_mode(logger)
    else:
        logger.info("Running in single prompt mode")
        run_single_mode(logger)


def run_single_mode(logger):
    """Run in single prompt mode."""
    prompt = input("Prompt: ")
    
    logger.info(f"Processing single prompt: {prompt[:50]}...")

    scorer = WayfinderScorer()
    router = DynamicRouter()
    client = ModelClient()

    try:
        decision = scorer.score(prompt)
        route = router.route(decision)

        print("\n===== ROUTING =====")
        print(f"Score      : {route.score:.2f}")
        print(f"Tier       : {route.tier}")
        print(f"Model      : {route.model.name}")
        print(f"Provider   : {route.model.provider}")
        print(f"Reason     : {route.explanation}")

        print("\n===== RESPONSE =====")

        response = client.generate(route.model, prompt)

        print(response)
        logger.info("Single prompt processing completed successfully")
        
    except Exception as e:
        logger.error(f"Error processing single prompt: {str(e)}")
        print(f"Error: {str(e)}")


def run_batch_mode(logger):
    """Run in batch mode with sample prompts."""
    try:
        loader = PromptLoader()
        prompts = loader.load()
        logger.info(f"Loaded {len(prompts)} prompts for batch processing")
        
        scorer = WayfinderScorer()
        router = DynamicRouter()
        client = ModelClient()
        
        processor = BatchProcessor(scorer, router, client)
        results = processor.process_batch(prompts)
        
        processor.print_results()
        processor.print_summary()
        
        logger.info("Batch processing completed")
        
    except Exception as e:
        logger.error(f"Error in batch mode: {str(e)}")
        print(f"Error: {str(e)}")


if __name__ == "__main__":
    main()