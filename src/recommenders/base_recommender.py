"""
Base Recommender - Abstract base class for all recommenders
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Optional, Any
import pandas as pd

class BaseRecommender(ABC):
    """Abstract base class for all recommenders"""
    
    @abstractmethod
    def fit(self, df: pd.DataFrame, **kwargs):
        """Fit the recommender on data"""
        pass
    
    @abstractmethod
    def recommend(self, **kwargs) -> List[Any]:
        """Generate recommendations"""
        pass
    
    @abstractmethod
    def save(self, path: str):
        """Save the model"""
        pass
    
    @abstractmethod
    def load(self, path: str):
        """Load the model"""
        pass