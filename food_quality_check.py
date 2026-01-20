import os
from groq import Groq
from dotenv import load_dotenv
import time
from typing import Dict
import base64

load_dotenv()

class FoodQualityChecker:
    def __init__(self):
        """Initialize Groq API for food quality analysis"""
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY not found in environment variables")
        
        self.client = Groq(api_key=api_key)
        self.model = "meta-llama/llama-4-scout-17b-16e-instruct"  # Groq's vision model
        self.max_retries = 3
        self.retry_delay = 2

    def check_quality(self, image_bytes: bytes) -> Dict[str, any]:
        """Analyze food quality from image"""
        
        # Convert bytes to base64
        base64_image = base64.b64encode(image_bytes).decode('utf-8')
        
        prompt = """
        Analyze this image and determine if it contains food items (vegetables, fruits, or food products).
        
        If it contains food items, evaluate:
        1. Freshness level (Fresh/Moderately Fresh/Not Fresh)
        2. Visual quality (any visible damage, bruises, mold, discoloration)
        3. Whether it's suitable for delivery to customers
        
        Provide response in this exact format:
        CONTAINS_FOOD: [YES/NO]
        FRESHNESS: [Fresh/Moderately Fresh/Not Fresh]
        QUALITY_SCORE: [0-10]
        SUITABLE_FOR_DELIVERY: [YES/NO]
        
        Be strict in your assessment - customer safety is paramount.
        """

        for attempt in range(self.max_retries):
            try:
                completion = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {
                            "role": "user",
                            "content": [
                                {"type": "text", "text": prompt},
                                {
                                    "type": "image_url",
                                    "image_url": {
                                        "url": f"data:image/jpeg;base64,{base64_image}"
                                    }
                                }
                            ]
                        }
                    ],
                    temperature=0.3,
                    max_tokens=500
                )
                
                result_text = completion.choices[0].message.content.strip()
                
                if not result_text:
                    raise Exception("Empty response from Groq API")
                
                # Parse response
                parsed_result = self._parse_response(result_text)
                
                if not parsed_result.get("contains_food"):
                    return {
                        "success": True,
                        "contains_food": False,
                        "message": "No food items detected in the image",
                        "suitable_for_delivery": False
                    }
                
                return {
                    "success": True,
                    "contains_food": True,
                    "freshness": parsed_result.get("freshness", "Unknown"),
                    "quality_score": parsed_result.get("quality_score", 0),
                    "suitable_for_delivery": parsed_result.get("suitable_for_delivery", False),
                    "reason": parsed_result.get("reason", ""),
                    "raw_analysis": result_text
                }
                
            except Exception as e:
                print(f"Attempt {attempt + 1} failed: {str(e)}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                    continue
                return {
                    "success": False,
                    "message": f"Failed to analyze image after {self.max_retries} attempts: {str(e)}",
                    "suitable_for_delivery": False,
                    "error_details": str(e)
                }

    def _parse_response(self, response_text: str) -> Dict[str, any]:
        """Parse Groq response into structured data"""
        result = {}
        
        lines = response_text.split('\n')
        for line in lines:
            if 'CONTAINS_FOOD:' in line:
                result['contains_food'] = 'YES' in line.upper()
            elif 'FRESHNESS:' in line:
                result['freshness'] = line.split(':', 1)[1].strip()
            elif 'QUALITY_SCORE:' in line:
                try:
                    score = line.split(':', 1)[1].strip()
                    score_num = ''.join(filter(lambda x: x.isdigit() or x == '.', score))
                    result['quality_score'] = float(score_num) if score_num else 0
                except:
                    result['quality_score'] = 0
            elif 'SUITABLE_FOR_DELIVERY:' in line:
                result['suitable_for_delivery'] = 'YES' in line.upper()
            elif 'REASON:' in line:
                result['reason'] = line.split(':', 1)[1].strip()
        
        return result

def check_food_quality(image_bytes: bytes) -> Dict[str, any]:
    """Main function to check food quality"""
    checker = FoodQualityChecker()
    return checker.check_quality(image_bytes)
