"""
Allergy Safe Recommender - Recommends allergy-safe alternatives
"""
import pandas as pd
from src.models.allergy_filter import AllergyFilter
from src.recommenders.base_recommender import BaseRecommender
from loguru import logger

class AllergySafeRecommender(BaseRecommender):
    """Recommender that ensures allergy-safe recommendations"""
    
    def __init__(self):
        self.allergy_filter = AllergyFilter()
        self.df = None
    
    def fit(self, df: pd.DataFrame, **kwargs):
        """Fit the allergy filter"""
        self.df = df.copy()
        self.allergy_filter.fit(df)
        logger.info(f"AllergySafeRecommender fitted with {len(self.df)} items")
    
    def recommend(self, user_allergies: list, top_k: int = 10, **kwargs) -> list:
        """Recommend allergy-safe items"""
        safe_df = self.allergy_filter.filter_by_allergies(user_allergies)
        
        if 'health_score' in safe_df.columns:
            safe_df = safe_df.nlargest(top_k, 'health_score')
        else:
            safe_df = safe_df.head(top_k)
        
        return [(row['item_id'], 1.0) for _, row in safe_df.iterrows()]
    
    def save(self, path: str):
        self.allergy_filter.save(path)
    
    def load(self, path: str):
        self.allergy_filter.load(path)