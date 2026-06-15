"""
Helper utilities for NutriSip
"""
import random
import hashlib
import re
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Tuple
import pandas as pd
import numpy as np
from loguru import logger

def generate_item_id(name: str, index: int) -> str:
    """Generate unique item ID from name and index"""
    prefix = name[:3].upper() if len(name) >= 3 else name.upper()
    return f"{prefix}{index:04d}"

def generate_uuid() -> str:
    """Generate a short UUID"""
    import uuid
    return str(uuid.uuid4())[:8]

def clean_text(text: str) -> str:
    """Clean text by removing special characters and extra spaces"""
    if not isinstance(text, str):
        return ""
    
    text = text.lower()
    text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def extract_keywords(text: str, top_n: int = 5) -> List[str]:
    """Extract keywords from text"""
    if not text:
        return []
    
    words = clean_text(text).split()
    word_freq = {}
    
    for word in words:
        if len(word) > 2:
            word_freq[word] = word_freq.get(word, 0) + 1
    
    sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
    return [word for word, _ in sorted_words[:top_n]]

def calculate_percentage(value: float, total: float) -> float:
    """Calculate percentage"""
    if total == 0:
        return 0.0
    return (value / total) * 100

def safe_divide(a: float, b: float, default: float = 0.0) -> float:
    """Safe division to avoid division by zero"""
    if b == 0:
        return default
    return a / b

def chunk_list(lst: List, chunk_size: int) -> List[List]:
    """Split a list into chunks"""
    return [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]

def format_currency(amount: float, currency: str = "PKR") -> str:
    """Format currency with proper symbol"""
    symbols = {
        "PKR": "₨",
        "USD": "$",
        "EUR": "€",
        "GBP": "£",
        "INR": "₹"
    }
    symbol = symbols.get(currency, currency)
    return f"{symbol} {amount:,.0f}"

def format_time(minutes: int) -> str:
    """Format minutes into readable time string"""
    if minutes < 60:
        return f"{minutes} min"
    hours = minutes // 60
    mins = minutes % 60
    if mins == 0:
        return f"{hours} hr"
    return f"{hours} hr {mins} min"

def get_timestamp() -> str:
    """Get current timestamp as string"""
    return datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

def hash_string(text: str) -> str:
    """Create a hash of a string"""
    return hashlib.md5(text.encode()).hexdigest()[:8]

def safe_json_parse(json_str: str, default: Any = None) -> Any:
    """Safely parse JSON string"""
    import json
    try:
        return json.loads(json_str)
    except (json.JSONDecodeError, TypeError):
        return default

def get_random_items(df: pd.DataFrame, n: int = 5) -> pd.DataFrame:
    """Get random items from dataframe"""
    if len(df) <= n:
        return df
    return df.sample(n=n, random_state=42)

def is_valid_email(email: str) -> bool:
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def truncate_string(text: str, max_length: int = 100) -> str:
    """Truncate string to max length"""
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."

def normalize_score(score: float, min_val: float = 0, max_val: float = 100) -> float:
    """Normalize a score to 0-100 range"""
    return max(min_val, min(max_val, score))

def get_health_category(score: float) -> str:
    """Get health category from score"""
    if score >= 80:
        return "Excellent"
    elif score >= 60:
        return "Good"
    elif score >= 40:
        return "Average"
    else:
        return "Poor"

def get_price_tier(price: float) -> str:
    """Get price tier from price"""
    if price < 200:
        return "Budget"
    elif price < 500:
        return "Economy"
    elif price < 1000:
        return "Standard"
    elif price < 2000:
        return "Premium"
    else:
        return "Luxury"


if __name__ == "__main__":
    print(f"Item ID: {generate_item_id('Chicken Soup', 1)}")
    print(f"Formatted price: {format_currency(1250, 'PKR')}")
    print(f"Formatted time: {format_time(75)}")
    print(f"Health category: {get_health_category(85)}")