"""
Tests for Model Modules
"""
import pytest
import pandas as pd
import numpy as np
import sys
sys.path.append('.')

from src.models.content_based import ContentBasedRecommender
from src.models.health_scorer import HealthScorer
from src.models.allergy_filter import AllergyFilter

@pytest.fixture
def sample_df():
    return pd.DataFrame({
        'item_id': [f'ITEM_{i}' for i in range(50)],
        'item_name': [f'Item_{i}' for i in range(50)],
        'category': np.random.choice(['Soup', 'Tea', 'Coffee'], 50),
        'health_score': np.random.randint(30, 100, 50),
        'price_pkr': np.random.randint(100, 1000, 50),
        'calories_per_serving': np.random.randint(50, 500, 50),
        'contains_dairy': np.random.choice(['Yes', 'No'], 50)
    })

class TestContentBasedRecommender:
    def test_fit_and_recommend(self, sample_df):
        model = ContentBasedRecommender()
        model.fit(sample_df)
        if len(sample_df) > 0:
            recs = model.recommend(sample_df.iloc[0]['item_id'], top_k=3)
            assert len(recs) <= 3

class TestHealthScorer:
    def test_score_calculation(self, sample_df):
        scorer = HealthScorer()
        item = sample_df.iloc[0]
        score = scorer.calculate_score(item)
        assert 0 <= score.total_score <= 100

class TestAllergyFilter:
    def test_filtering(self, sample_df):
        filter_obj = AllergyFilter()
        filter_obj.fit(sample_df)
        filtered = filter_obj.filter_by_allergies(['dairy'])
        assert len(filtered) <= len(sample_df)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])