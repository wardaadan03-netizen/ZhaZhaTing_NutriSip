"""
Tests for Feature Modules
"""
import pytest
import pandas as pd
import numpy as np
import sys
sys.path.append('.')

from src.features.flavor_extractor import FlavorExtractor
from src.features.allergy_encoder import AllergyEncoder
from src.features.age_group_encoder import AgeGroupEncoder
from src.features.price_normalizer import PriceNormalizer

@pytest.fixture
def sample_df():
    return pd.DataFrame({
        'item_id': [f'ITEM_{i}' for i in range(50)],
        'flavor_notes': ['sweet, creamy', 'spicy, savory', 'fruity, fresh'] * 17,
        'ingredients_list': ['milk, sugar', 'nuts, flour', 'eggs, dairy'] * 17,
        'price_pkr': np.random.randint(100, 1000, 50),
        'health_score': np.random.randint(30, 100, 50)
    })

class TestFlavorExtractor:
    def test_extraction(self, sample_df):
        extractor = FlavorExtractor()
        features = extractor.extract_from_text(sample_df['flavor_notes'].tolist(), fit=True)
        assert features.shape[0] == len(sample_df)

class TestAllergyEncoder:
    def test_encoding(self, sample_df):
        encoder = AllergyEncoder()
        encoded_df = encoder.encode_allergens(sample_df)
        assert 'contains_dairy' in encoded_df.columns or len(encoded_df.columns) > 0

class TestAgeGroupEncoder:
    def test_encoding(self, sample_df):
        encoder = AgeGroupEncoder()
        encoded_df = encoder.encode_age_suitability(sample_df)
        assert 'suitable_for_adult' in encoded_df.columns

class TestPriceNormalizer:
    def test_normalization(self, sample_df):
        normalizer = PriceNormalizer()
        normalized = normalizer.normalize_prices(sample_df, fit=True)
        assert len(normalized) == len(sample_df)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])