"""
Tests for Utility Modules
"""
import pytest
import sys
sys.path.append('.')

from src.utils.helpers import (
    generate_item_id, clean_text, format_currency, 
    format_time, get_health_category, get_price_tier
)
from src.utils.validators import DataValidator, InputValidator

class TestHelpers:
    """Test helper functions"""
    
    def test_generate_item_id(self):
        item_id = generate_item_id("Chicken Soup", 1)
        assert len(item_id) >= 4
    
    def test_clean_text(self):
        cleaned = clean_text("Hello, World! 123")
        assert "hello" in cleaned
    
    def test_format_currency(self):
        formatted = format_currency(1250, "PKR")
        assert "₨" in formatted or "1250" in formatted
    
    def test_format_time(self):
        formatted = format_time(75)
        assert "1 hr" in formatted or "75" in formatted
    
    def test_get_health_category(self):
        assert get_health_category(85) in ["Excellent", "Good", "Average", "Poor"]
    
    def test_get_price_tier(self):
        assert get_price_tier(150) in ["Budget", "Economy", "Standard", "Premium", "Luxury"]

class TestValidators:
    """Test validator functions"""
    
    def test_validate_price(self):
        assert DataValidator.validate_price(100) == True
        assert DataValidator.validate_price(-10) == False
    
    def test_validate_health_score(self):
        assert DataValidator.validate_health_score(75) == True
        assert DataValidator.validate_health_score(150) == False


if __name__ == "__main__":
    pytest.main([__file__, "-v"]) 