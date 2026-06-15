"""
Validation utilities for NutriSip
"""
from typing import Any, Dict, List, Optional, Tuple
import re
from loguru import logger

class DataValidator:
    """Validator for data integrity and quality"""
    
    @staticmethod
    def validate_item(item: Dict) -> Tuple[bool, List[str]]:
        """
        Validate an item dictionary
        
        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []
        
        # Required fields
        required_fields = ['item_name', 'category']
        for field in required_fields:
            if field not in item or not item[field]:
                errors.append(f"Missing required field: {field}")
        
        # Category validation
        valid_categories = ['Soup', 'Tea', 'Coffee', 'Smoothie', 'Juice', 'Milkshake', 'Detox Water']
        if 'category' in item and item['category'] not in valid_categories:
            errors.append(f"Invalid category: {item['category']}")
        
        # Numeric validation
        numeric_fields = ['calories_per_serving', 'price_pkr', 'health_score']
        for field in numeric_fields:
            if field in item and item[field] is not None:
                try:
                    value = float(item[field])
                    if value < 0:
                        errors.append(f"Negative value for {field}: {value}")
                except (ValueError, TypeError):
                    errors.append(f"Invalid numeric value for {field}: {item[field]}")
        
        # Health score range
        if 'health_score' in item and item['health_score'] is not None:
            if not (0 <= item['health_score'] <= 100):
                errors.append(f"Health score out of range (0-100): {item['health_score']}")
        
        return len(errors) == 0, errors
    
    @staticmethod
    def validate_dataframe(df: Any) -> Tuple[bool, List[str]]:
        """Validate a DataFrame"""
        errors = []
        
        if not hasattr(df, 'shape'):
            errors.append("Input is not a DataFrame")
            return False, errors
        
        if df.empty:
            errors.append("DataFrame is empty")
        
        required_cols = ['item_id', 'item_name', 'category']
        missing_cols = [col for col in required_cols if col not in df.columns]
        if missing_cols:
            errors.append(f"Missing columns: {missing_cols}")
        
        return len(errors) == 0, errors
    
    @staticmethod
    def validate_email(email: str) -> bool:
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    @staticmethod
    def validate_price(price: Any) -> bool:
        """Validate price value"""
        try:
            price_float = float(price)
            return price_float >= 0 and price_float <= 10000
        except (ValueError, TypeError):
            return False
    
    @staticmethod
    def validate_health_score(score: Any) -> bool:
        """Validate health score"""
        try:
            score_float = float(score)
            return 0 <= score_float <= 100
        except (ValueError, TypeError):
            return False
    
    @staticmethod
    def validate_category(category: str) -> bool:
        """Validate category"""
        valid = ['Soup', 'Tea', 'Coffee', 'Smoothie', 'Juice', 'Milkshake', 'Detox Water']
        return category in valid
    
    @staticmethod
    def validate_allergies(allergies: List[str]) -> List[str]:
        """Validate and normalize allergy list"""
        valid_allergies = ['dairy', 'nuts', 'gluten', 'soy', 'eggs', 'shellfish']
        return [a.lower() for a in allergies if a.lower() in valid_allergies]


class InputValidator:
    """Validator for API inputs"""
    
    @staticmethod
    def validate_recommendation_request(request: Dict) -> Tuple[bool, str]:
        """Validate recommendation request"""
        if not isinstance(request, dict):
            return False, "Request must be a dictionary"
        
        # Validate top_k
        top_k = request.get('top_k', 10)
        if not isinstance(top_k, int) or top_k < 1 or top_k > 50:
            return False, "top_k must be between 1 and 50"
        
        # Validate allergies
        allergies = request.get('user_allergies', [])
        if not isinstance(allergies, list):
            return False, "user_allergies must be a list"
        
        return True, ""
    
    @staticmethod
    def validate_search_query(query: str) -> Tuple[bool, str]:
        """Validate search query"""
        if not query or not isinstance(query, str):
            return False, "Query must be a non-empty string"
        
        if len(query) > 100:
            return False, "Query too long (max 100 characters)"
        
        return True, ""


if __name__ == "__main__":
    # Test validators
    valid_item = {
        'item_name': 'Test Soup',
        'category': 'Soup',
        'calories_per_serving': 250,
        'price_pkr': 500,
        'health_score': 75
    }
    
    is_valid, errors = DataValidator.validate_item(valid_item)
    print(f"Valid item: {is_valid}, errors: {errors}")
    
    invalid_item = {'item_name': '', 'category': 'Invalid'}
    is_valid, errors = DataValidator.validate_item(invalid_item)
    print(f"Invalid item: {is_valid}, errors: {errors}")