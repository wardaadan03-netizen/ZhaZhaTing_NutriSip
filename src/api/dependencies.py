"""
API Dependencies - Dependency injection for API routes
"""
from functools import lru_cache
from typing import Optional
from src.data.loader import DataLoader
from src.models.hybrid_recommender import HybridRecommender
from src.features.feature_engineering import FeatureEngineer

# Global instances (singleton pattern)
_data_loader: Optional[DataLoader] = None
_recommender: Optional[HybridRecommender] = None
_feature_engineer: Optional[FeatureEngineer] = None

@lru_cache(maxsize=1)
def get_data_loader() -> DataLoader:
    """Get cached DataLoader instance"""
    global _data_loader
    if _data_loader is None:
        _data_loader = DataLoader(use_cache=True)
    return _data_loader

@lru_cache(maxsize=1)
def get_recommender() -> HybridRecommender:
    """Get cached recommender instance"""
    global _recommender
    if _recommender is None:
        _recommender = HybridRecommender()
        try:
            _recommender.load_model("models/trained/hybrid_recommender.pkl")
        except FileNotFoundError:
            # Load sample data and fit for demo
            loader = get_data_loader()
            df = loader.load_dataset(sample_size=5000)
            _recommender.fit(df)
    return _recommender

@lru_cache(maxsize=1)
def get_feature_engineer() -> FeatureEngineer:
    """Get cached feature engineer instance"""
    global _feature_engineer
    if _feature_engineer is None:
        _feature_engineer = FeatureEngineer()
        try:
            _feature_engineer.load("models/trained/feature_engineer.pkl")
        except FileNotFoundError:
            # Create new instance for demo
            _feature_engineer = FeatureEngineer()
    return _feature_engineer

def get_current_user(api_key: Optional[str] = None):
    """Get current user from API key (simplified)"""
    # In production, validate JWT token or API key
    return {"user_id": "demo_user", "is_authenticated": True}