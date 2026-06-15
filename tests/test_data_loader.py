"""
Tests for Data Loader Module
"""
import pytest
import pandas as pd
import numpy as np
from pathlib import Path
import sys
sys.path.append('.')

from src.data.loader import DataLoader

class TestDataLoader:
    """Test cases for DataLoader"""
    
    @pytest.fixture
    def loader(self):
        return DataLoader(use_cache=False)
    
    def test_initialization(self, loader):
        assert loader is not None
        assert loader.data_path is not None
    
    def test_load_dataset(self, loader):
        df = loader.load_dataset(sample_size=100)
        assert len(df) <= 100
        assert 'item_id' in df.columns or len(df.columns) > 0
    
    def test_load_item_by_id(self, loader):
        df = loader.load_dataset(sample_size=50)
        if len(df) > 0:
            first_id = df.iloc[0]['item_id'] if 'item_id' in df.columns else df.index[0]
            item = loader.load_item_by_id(first_id)
            assert item is not None
    
    def test_get_statistics(self, loader):
        stats = loader.get_statistics()
        assert 'total_items' in stats
        assert isinstance(stats['total_items'], int)
    
    def test_search_items(self, loader):
        results = loader.search_items("chicken", limit=10)
        assert len(results) <= 10


if __name__ == "__main__":
    pytest.main([__file__, "-v"])