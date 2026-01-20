# Bodega AI - Food Quality Checker

Simple FastAPI app for food delivery bodegas. Upload pics of food or product labels, get quick checks on freshness, expiry, and if it's good to ship. Built with Groq and Gemini APIs for vision analysis.[file:4][file:2][file:1]

## What It Does
- **Food Quality**: Snap veggies/fruits/food, see if fresh, quality score (0-10), safe for delivery?[file:4]
- **Product Expiry**: Photo of label/packaging, pulls expiry date, days left, status (GOOD/CAUTION/EXPIRED).[file:2]
- **Generate Images**: Type a food name (like "tomato"), makes pro-looking pic in a basket for your app.[file:1]

Main API ties it all together in Bodega_AI.py.[file:3]

## Quick Setup
1. Clone or drop these files in a folder.
2. Get API keys: Gemini (Google AI Studio) and Groq.
3. Make `.env`:
   ```
   GEMINI_API_KEY=your_gemini_key
   GROQ_API_KEY=your_groq_key
   ```
4. `pip install fastapi uvicorn python-dotenv google-generativeai groq pillow`
5. Run: `uvicorn Bodega_AI:app --reload`
6. Hit http://localhost:8000/docs for Swagger UI.

## Endpoints
| Endpoint | Method | What It Does | Example |
|----------|--------|--------------|---------|
| /health | GET | Ping if running | curl http://localhost:8000/health |
| /api/generate-food-image/{itemname} | GET | Gen food pic | /api/generate-food-image/apple |
| /api/check-food-quality | POST | Upload food pic | multipart form, field "image" |
| /api/check-product-expiry | POST | Upload label pic | multipart form, field "image" |[file:3]

Images must be JPEG/PNG under a few MB. App handles retries if API flakes.

## Notes
- Strict on safety: errs on "not suitable" if blurry/unclear.
- CORS enabled for frontend.
- Runs on port 8000, change in code.
- For production: Dockerize, add rate limits, HTTPS.

Tested on Colab/local Python 3.10+. Hit me up if bugs.[file:3][file:4][file:2][file:1]