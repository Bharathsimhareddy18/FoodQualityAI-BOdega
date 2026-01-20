from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from typing import Optional
import os


# Import feature modules
from food_image_gen import generate_image
from food_quality_check1 import check_food_quality
from product_check import check_product_expiry


# Initialize FastAPI app
app = FastAPI(
    title="Bodega AI - Food Quality Control API",
    description="AI-powered food quality control system for delivery services",
    version="1.0.0"
)


# Add CORS middleware for cross-origin requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "message": "Welcome to Bodega AI API",
        "version": "1.0.0",
        "status": "running",
        "endpoints": {
            "generate_food_image": "/api/generate-food-image/{item_name}",
            "check_food_quality": "/api/check-food-quality",
            "check_product_expiry": "/api/check-product-expiry",
            "health": "/health",
            "docs": "/docs"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "Bodega AI", "version": "1.0.0"}


@app.get("/api/generate-food-image/{item_name}")
async def generate_food_image_endpoint(item_name: str):
    """
    Generate image of a food item in a basket
    
    Parameters:
    - item_name: Name of the vegetable, fruit, or food item (in URL path)
    
    Example:
    - GET /api/generate-food-image/tomato
    - GET /api/generate-food-image/apple
    
    Returns:
    - success: Boolean indicating if generation was successful
    - message: Status message
    - item_name: Name of the food item
    """
    try:
        if not item_name or item_name.strip() == "":
            raise HTTPException(status_code=400, detail="item_name cannot be empty")
        
        # URL decode and clean the item name
        cleaned_item_name = item_name.strip().replace("%20", " ")
        
        result = generate_image(cleaned_item_name)
        
        if not result["success"]:
            return JSONResponse(
                status_code=400,
                content=result
            )
        
        return JSONResponse(
            status_code=200,
            content={
                "success": result["success"],
                "message": result["message"],
                "item_name": result["item_name"]
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"success": False, "message": f"Server error: {str(e)}"}
        )


@app.post("/api/check-food-quality")
async def check_food_quality_endpoint(image: UploadFile = File(...)):
    """
    Analyze food quality from uploaded image
    
    Parameters:
    - image: Image file containing vegetables, fruits, or food items (multipart/form-data)
    
    How to call from your app:
    - Send POST request with image file as multipart/form-data
    - Field name: "image"
    
    Returns:
    - success: Boolean indicating if analysis was successful
    - contains_food: Whether food items were detected
    - freshness: Freshness level (Fresh/Moderately Fresh/Not Fresh)
    - quality_score: Score from 0-10
    - suitable_for_delivery: Boolean indicating if suitable for delivery
    - reason: Explanation of the assessment
    """
    try:
        # Validate file type
        if not image.content_type or not image.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        # Read image bytes
        image_bytes = await image.read()
        
        if len(image_bytes) == 0:
            raise HTTPException(status_code=400, detail="Empty image file")
        
        # Analyze quality
        result = check_food_quality(image_bytes)
        
        return JSONResponse(
            status_code=200 if result.get("success") else 400,
            content=result
        )
        
    except HTTPException:
        raise
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"success": False, "message": f"Error analyzing image: {str(e)}"}
        )


@app.post("/api/check-product-expiry")
async def check_product_expiry_endpoint(image: UploadFile = File(...)):
    """
    Check product expiry date from package label image
    
    Parameters:
    - image: Image file of product label/packaging with expiry information (multipart/form-data)
    
    How to call from your app:
    - Send POST request with image file as multipart/form-data
    - Field name: "image"
    
    Returns:
    - success: Boolean indicating if analysis was successful
    - expiry_date_found: Whether expiry date was detected
    - expiry_date: Extracted expiry date
    - days_remaining: Days until expiry
    - safe_for_delivery: Boolean indicating if safe for delivery
    - status: GOOD/CAUTION/EXPIRED
    - reason: Explanation of the assessment
    """
    try:
        # Validate file type
        if not image.content_type or not image.content_type.startswith("image/"):
            raise HTTPException(status_code=400, detail="File must be an image")
        
        # Read image bytes
        image_bytes = await image.read()
        
        if len(image_bytes) == 0:
            raise HTTPException(status_code=400, detail="Empty image file")
        
        # Check expiry
        result = check_product_expiry(image_bytes)
        
        return JSONResponse(
            status_code=200 if result.get("success") else 400,
            content=result
        )
        
    except HTTPException:
        raise
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"success": False, "message": f"Error analyzing image: {str(e)}"}
        )


# Error handlers
@app.exception_handler(404)
async def not_found_handler(request, exc):
    return JSONResponse(
        status_code=404,
        content={"message": "Endpoint not found", "path": str(request.url)}
    )


@app.exception_handler(500)
async def internal_error_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={"message": "Internal server error", "detail": str(exc)}
    )


if __name__ == "__main__":
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(
        "Bodega_AI:app",
        host="0.0.0.0",
        port=port,
        reload=False
    )
