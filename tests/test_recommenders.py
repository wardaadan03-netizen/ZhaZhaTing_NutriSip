"""
Tests for Recommender Modules
"""
import pytest
import pandas as pd
import numpy as np
import sys
sys.path.append('.')

from src.recommenders.flavor_recommender import FlavorRecommender
from src.recommenders.health_recommender import HealthRecommender
from src.recommenders.price_aware_recommender import PriceAwareRecommender

@pytest.fixture
def sample_df():
    return pd.DataFrame({
        'item_id': [f'ITEM_{i}' for i in range(50)],
        'item_name': [f'Item_{i}' for i in range(50)],
        'category': np.random.choice(['Soup', 'Tea'], 50),
        'flavor_notes': ['sweet', 'spicy', 'creamy'] * 17,
        'health_score': np.random.randint(30, 100, 50),
        'price_pkr': np.random.randint(100, 1000, 50)
    })

class TestFlavorRecommender:
    def test_recommend(self, sample_df):
        recommender = FlavorRecommender()
        recommender.fit(sample_df)
        recs = recommender.recommend(flavor_profile="sweet", top_k=5)
        assert len(recs) <= 5

class TestHealthRecommender:
    def test_recommend(self, sample_df):
        recommender = HealthRecommender(min_health_score=60)
        recommender.fit(sample_df)
        recs = recommender.recommend(top_k=5)
        assert len(recs) <= 5

class TestPriceAwareRecommender:
    def test_recommend(self, sample_df):
        recommender = PriceAwareRecommender()
        recommender.fit(sample_df)
        recs = recommender.recommend(budget=500, top_k=5)
        assert len(recs) <= 5


if __name__ == "__main__":
    pytest.main([__file__, "-v"])