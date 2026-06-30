# Wayfinder Router Lab

A local playground to experiment with Wayfinder routing before integrating it into the main AI assistant.

## Features

- Dynamic routing based on prompt complexity
- Multiple models (HuggingFace, Gemini) via LiteLLM
- Wayfinder complexity scoring (calibrated from labeled examples)
- Tiered routing config (simple / moderate / complex)
- Routing explanation and decision logging
- Single-prompt and batch processing modes

## Setup

1. Install dependencies: `pip install -r requirements.txt`
2. Set environment variables in `.env`:
   - `HUGGINGFACE_API_KEY` (get from huggingface.co/settings/tokens)
   - `GEMINI_API_KEY` (get from makersuite.google.com/app/apikey)
3. Configure routing tiers in `routing.json` and available models in `models.json`
4. Run: `python app.py`

## Notes

- HuggingFace free-tier inference can be slow/unreliable (cold starts, occasional 504s)
- Wayfinder scoring is calibrated via `wayfinder-router calibrate` against labeled prompts
- Custom scoring logic in `scorer.py` enhances complexity detection for technical prompts