import os
import google.generativeai as genai
from dotenv import load_dotenv
import time
from typing import Dict
from PIL import Image
import io
from datetime import datetime

load_dotenv()

class ProductExpiryChecker:
    def __init__(self):
        """Initialize Gemini API for product expiry analysis"""
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables")
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash-exp')
        self.max_retries = 3
        self.retry_delay = 2

    def check_expiry(self, image_bytes: bytes) -> Dict[str, any]:
        """Analyze product expiry information from image"""
        
        current_date = datetime.now().strftime("%Y-%m-%d")
        
        prompt = f"""
        Analyze this product label/packaging image and extract expiry information.
        Today's date is: {current_date}
        
        Look for:
        - Expiry Date / Best Before / Use By date
        - Manufacturing Date with shelf life information
        - Any date format (DD/MM/YYYY, MM/YYYY, etc.)
        
        Determine if the product is safe to deliver to customers based on:
        1. If expired or expiring within 3 days - NOT suitable
        2. If expiring within 7 days - mention caution
        3. If more than 7 days remaining - suitable
        
        Provide response in this exact format:
        EXPIRY_DATE_FOUND: [YES/NO]
        EXPIRY_DATE: [date if found]
        MANUFACTURING_DATE: [date if found]
        DAYS_REMAINING: [number or EXPIRED]
        SAFE_FOR_DELIVERY: [YES/NO]
        STATUS: [GOOD/CAUTION/EXPIRED]
        
        Be conservative - if dates are unclear or image quality is poor, mark as NOT suitable.
        """

        for attempt in range(self.max_retries):
            try:
                # Convert bytes to PIL Image
                image = Image.open(io.BytesIO(image_bytes))
                
                # Generate content with image
                response = self.model.generate_content([prompt, image])
                result_text = response.text.strip()
                
                # Parse response
                parsed_result = self._parse_response(result_text)
                
                if not parsed_result.get("expiry_date_found"):
                    return {
                        "success": True,
                        "expiry_date_found": False,
                        "message": "No expiry date information detected in the image",
                        "safe_for_delivery": False,
                        "reason": "Cannot verify product freshness without expiry information"
                    }
                
                return {
                    "success": True,
                    "expiry_date_found": True,
                    "expiry_date": parsed_result.get("expiry_date", "Not found"),
                    "manufacturing_date": parsed_result.get("manufacturing_date", "Not found"),
                    "days_remaining": parsed_result.get("days_remaining", "Unknown"),
                    "safe_for_delivery": parsed_result.get("safe_for_delivery", False),
                    "status": parsed_result.get("status", "UNKNOWN"),
                    "reason": parsed_result.get("reason", ""),
                    "raw_analysis": result_text
                }
                
            except Exception as e:
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                    continue
                return {
                    "success": False,
                    "message": f"Failed to analyze product after {self.max_retries} attempts: {str(e)}",
                    "safe_for_delivery": False
                }

    def _parse_response(self, response_text: str) -> Dict[str, any]:
        """Parse Gemini response into structured data"""
        result = {}
        
        lines = response_text.split('\n')
        for line in lines:
            if 'EXPIRY_DATE_FOUND:' in line:
                result['expiry_date_found'] = 'YES' in line.upper()
            elif 'EXPIRY_DATE:' in line and 'FOUND' not in line:
                result['expiry_date'] = line.split(':', 1)[1].strip()
            elif 'MANUFACTURING_DATE:' in line:
                result['manufacturing_date'] = line.split(':', 1)[1].strip()
            elif 'DAYS_REMAINING:' in line:
                result['days_remaining'] = line.split(':', 1)[1].strip()
            elif 'SAFE_FOR_DELIVERY:' in line:
                result['safe_for_delivery'] = 'YES' in line.upper()
            elif 'STATUS:' in line:
                result['status'] = line.split(':', 1)[1].strip()
            elif 'REASON:' in line:
                result['reason'] = line.split(':', 1)[1].strip()
        
        return result

def check_product_expiry(image_bytes: bytes) -> Dict[str, any]:
    """Main function to check product expiry"""
    checker = ProductExpiryChecker()
    return checker.check_expiry(image_bytes)
