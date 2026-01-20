import os
import google.generativeai as genai
from dotenv import load_dotenv
import time
import base64
from typing import Optional, Dict
from io import BytesIO

load_dotenv()

class FoodImageGenerator:
    def __init__(self):
        """Initialize Gemini API for image generation"""
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables")
        genai.configure(api_key=api_key)
        # Use the image generation model
        self.model = genai.GenerativeModel('imagen-3.0-generate-001')
        self.max_retries = 3
        self.retry_delay = 2

    def is_food_item(self, item_name: str) -> bool:
        """Check if the input is a valid food item using Gemini"""
        prompt = f"""
        Determine if '{item_name}' is a food item (vegetable, fruit, or any edible food product).
        Respond with only 'YES' or 'NO'.
        """
        
        for attempt in range(self.max_retries):
            try:
                response = self.model.generate_content(prompt)
                result = response.text.strip().upper()
                return 'YES' in result
            except Exception as e:
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                    continue
                raise Exception(f"Failed to validate food item after {self.max_retries} attempts: {str(e)}")

    def generate_food_image(self, item_name: str) -> Dict[str, any]:
        """Generate image of food item in a basket"""
        # First check if it's a food item
        if not self.is_food_item(item_name):
            return {
                "success": False,
                "message": f"'{item_name}' is not a valid food item. Only vegetables, fruits, and food products are allowed.",
                "image_base64": None
            }

        prompt = f"""
        Generate a high-quality, professional photograph of fresh {item_name} displayed in a woven basket.
        The image should be:
        - Well-lit and appetizing
        - Clean and professional looking
        - Suitable for a food delivery app
        - Show the {item_name} arranged naturally in the basket
        - Photorealistic style
        """

        for attempt in range(self.max_retries):
            try:
                response = self.model.generate_content(prompt)
                
                # Extract image from response
                image_base64 = None
                if hasattr(response, 'candidates') and response.candidates:
                    for part in response.candidates[0].content.parts:
                        # Check if there's inline image data
                        if hasattr(part, 'inline_data') and part.inline_data:
                            # Convert binary data to base64
                            image_base64 = base64.b64encode(part.inline_data.data).decode('utf-8')
                            break
                
                if image_base64:
                    return {
                        "success": True,
                        "message": f"Successfully generated image for {item_name}",
                        "image_base64": image_base64,
                        "item_name": item_name,
                        "mime_type": "image/png"
                    }
                else:
                    # If no image was generated, provide a note
                    return {
                        "success": True,
                        "message": f"Image generation requested for {item_name}. Note: The model may not support direct image generation. Consider using Imagen model or saving text description.",
                        "image_base64": None,
                        "item_name": item_name,
                        "description": response.text if hasattr(response, 'text') else "No description available"
                    }
                    
            except Exception as e:
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                    continue
                return {
                    "success": False,
                    "message": f"Failed to generate image after {self.max_retries} attempts: {str(e)}",
                    "image_base64": None
                }

def generate_image(item_name: str) -> Dict[str, any]:
    """Main function to generate food image"""
    generator = FoodImageGenerator()
    return generator.generate_food_image(item_name)
