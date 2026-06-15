"""
Constants Module - Global constants used across the application
"""
from pathlib import Path
from typing import Dict, List

# ============================================
# Paths
# ============================================

ROOT_DIR = Path(__file__).parent.parent.parent
DATA_DIR = ROOT_DIR / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
EXTERNAL_DATA_DIR = DATA_DIR / "external"
IMAGES_DIR = DATA_DIR / "images"
GIFS_DIR = DATA_DIR / "gifs"

MODELS_DIR = ROOT_DIR / "models"
TRAINED_MODELS_DIR = MODELS_DIR / "trained"

LOGS_DIR = ROOT_DIR / "logs"

# ============================================
# Categories
# ============================================

CATEGORIES = [
    'Soup',
    'Tea',
    'Coffee',
    'Smoothie',
    'Juice',
    'Milkshake',
    'Detox Water',
    'Health Drink'
]

CATEGORY_ICONS = {
    'Soup': '🍜',
    'Tea': '🍵',
    'Coffee': '☕',
    'Smoothie': '🥤',
    'Juice': '🧃',
    'Milkshake': '🥛',
    'Detox Water': '💧',
    'Health Drink': '💪'
}

# ============================================
# Difficulty Levels
# ============================================

DIFFICULTY_LEVELS = ['Easy', 'Medium', 'Hard', 'Legendary']

DIFFICULTY_COLORS = {
    'Easy': '#2ecc71',
    'Medium': '#f39c12',
    'Hard': '#e74c3c',
    'Legendary': '#9b59b6'
}

# ============================================
# Health Score Thresholds
# ============================================

HEALTH_SCORE_THRESHOLDS = {
    'excellent': 85,
    'good': 70,
    'average': 50,
    'poor': 30
}

HEALTH_CATEGORIES = {
    'excellent': 'Excellent',
    'good': 'Good',
    'average': 'Average',
    'poor': 'Poor'
}

HEALTH_COLORS = {
    'excellent': '#2ecc71',
    'good': '#27ae60',
    'average': '#f39c12',
    'poor': '#e74c3c'
}

# ============================================
# Allergens
# ============================================

COMMON_ALLERGENS = ['dairy', 'nuts', 'gluten', 'soy', 'eggs', 'shellfish', 'sesame']

ALLERGEN_ICONS = {
    'dairy': '🥛',
    'nuts': '🥜',
    'gluten': '🌾',
    'soy': '🫘',
    'eggs': '🥚',
    'shellfish': '🦐',
    'sesame': '🌿'
}

# ============================================
# Age Groups
# ============================================

AGE_GROUPS = {
    'infant': (0, 1),
    'toddler': (1, 3),
    'child': (4, 8),
    'preteen': (9, 12),
    'teen': (13, 17),
    'young_adult': (18, 25),
    'adult': (26, 40),
    'middle_age': (41, 60),
    'senior': (60, 120)
}

AGE_GROUP_LABELS = list(AGE_GROUPS.keys())

# ============================================
# Price Tiers
# ============================================

PRICE_TIERS = {
    'budget': (0, 200),
    'economy': (200, 400),
    'standard': (400, 700),
    'premium': (700, 1000),
    'luxury': (1000, float('inf'))
}

PRICE_TIER_LABELS = list(PRICE_TIERS.keys())

# ============================================
# API Settings
# ============================================

API_VERSION = "v1"
API_PREFIX = f"/api/{API_VERSION}"
API_TITLE = "NutriSip API"
API_DESCRIPTION = "Global Healthy Beverage & Soup Recommender System"
API_VERSION_STR = "1.0.0"

# ============================================
# Rate Limiting
# ============================================

DEFAULT_RATE_LIMIT = 100  # requests per minute
MAX_TOP_K = 50
DEFAULT_TOP_K = 10

# ============================================
# Cache Settings
# ============================================

CACHE_TTL = 3600  # seconds
CACHE_MAX_SIZE = 1000

# ============================================
# Model Parameters
# ============================================

DEFAULT_CONTENT_WEIGHT = 0.4
DEFAULT_COLLAB_WEIGHT = 0.3
DEFAULT_CONTEXT_WEIGHT = 0.2
DEFAULT_POPULARITY_WEIGHT = 0.1

# ============================================
# File Names
# ============================================

DATASET_FILENAME = "nutrisip_dataset_80k_rows_400_cols.csv"
CLEANED_DATASET_FILENAME = "cleaned_dataset.parquet"
SIMILARITY_MATRIX_FILENAME = "item_similarity_matrix.npy"

# ============================================
# External Files
# ============================================

ALLERGY_SUBSTITUTES_FILE = "allergy_substitutes.csv"
INGREDIENT_SYNONYMS_FILE = "ingredient_synonyms.csv"
AGE_GROUP_MAPPING_FILE = "age_group_mapping.csv"

# ============================================
# Logging
# ============================================

LOG_FORMAT = "{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} | {message}"
LOG_ROTATION = "1 day"
LOG_RETENTION = "30 days"

# ============================================
# Environment Variables
# ============================================

ENV_APP_ENV = "APP_ENV"
ENV_DEBUG = "DEBUG"
ENV_API_HOST = "API_HOST"
ENV_API_PORT = "API_PORT"
ENV_API_KEY = "API_KEY"
ENV_DATABASE_URL = "DATABASE_URL"
ENV_REDIS_URL = "REDIS_URL"
ENV_LOG_LEVEL = "LOG_LEVEL"

# ============================================
# Default Values
# ============================================

DEFAULT_HOST = "0.0.0.0"
DEFAULT_PORT = 8000
DEFAULT_LOG_LEVEL = "INFO"
DEFAULT_ENVIRONMENT = "development"

# ============================================
# Help Text
# ============================================

HELP_TEXT = """
🍜 NutriSip - Global Healthy Beverage & Soup Recommender

Commands:
  - python src/api/app.py          Start API server
  - python scripts/generate_dataset.py  Generate dataset
  - python scripts/train_model.py       Train models
  - streamlit run src/visualization/dashboard.py  Start dashboard

API Endpoints:
  - GET  /                 API info
  - GET  /health           Health check
  - POST /api/v1/recommend Get recommendations
  - GET  /api/v1/search    Search items
  - GET  /api/v1/item/{id} Get item details

For more info, visit: http://localhost:8000/docs
"""


if __name__ == "__main__":
    print("Constants Module")
    print(f"Categories: {CATEGORIES}")
    print(f"API Prefix: {API_PREFIX}")
    print(HELP_TEXT)