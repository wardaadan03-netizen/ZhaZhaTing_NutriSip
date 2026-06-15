"""
Tests for Data Cleaner Module
"""
import pytest
import pandas as pd
import numpy as np
import sys
sys.path.append('.')

from src.data.cleaner import DataCleaner

@pytest.fixture
def sample_df():
    """Create sample dataframe for testing"""
    return pd.DataFrame({
        'item_id': [f'ITEM_{i}' for i in range(100)],
        'item_name': [f'Item_{i}' for i in range(100)],
        'category': np.random.choice(['Soup', 'Tea', 'Coffee'], 100),
        'country': np.random.choice(['Pakistan', 'India', 'Japan'], 100),
        'health_score': np.random.randint(30, 100, 100),
        'price_pkr': np.random.randint(100, 1000, 100)
    })

class TestDataCleaner:
    """Test cases for DataCleaner"""
    
    def test_initialization(self, sample_df):
        cleaner = DataCleaner(sample_df)
        assert cleaner.df is not None
    
    def test_missing_values(self, sample_df):
        # Add missing values
        sample_df.loc[0, 'health_score'] = np.nan
        cleaner = DataCleaner(sample_df)
        cleaned_df = cleaner._handle_missing_values()
        assert cleaned_df['health_score'].isnull().sum() == 0
    
    def test_duplicate_removal(self, sample_df):
        # Add duplicate
        duplicate = sample_df.iloc[0:1]
        df_with_dupes = pd.concat([sample_df, duplicate], ignore_index=True)
        cleaner = DataCleaner(df_with_dupes)
        cleaned_df = cleaner._remove_duplicates()
        assert len(cleaned_df) < len(df_with_dupes)
    
    def test_typo_fixing(self, sample_df):
        sample_df.loc[0, 'country'] = 'Pakinstan'
        cleaner = DataCleaner(sample_df)
        cleaned_df = cleaner._fix_typos()
        assert cleaned_df.loc[0, 'country'] == 'Pakistan'


if __name__ == "__main__":
    pytest.main([__file__, "-v"])