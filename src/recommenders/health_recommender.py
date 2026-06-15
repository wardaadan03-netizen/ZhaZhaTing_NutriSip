"""
Health Recommender - Recommends based on health scores
"""
import pandas as pd
import numpy as np
from src.models.health_scorer import HealthScorer
from src.recommenders.base_recommender import BaseRecommender
from loguru import logger

class HealthRecommender(BaseRecommender):
    """Recommender that prioritizes healthy items"""
    
    def __init__(self, min_health_score: int = 70):
        self.min_health_score = min_health_score
        self.health_scorer = HealthScorer()
        self.df = None
    
    def fit(self, df: pd.DataFrame, **kwargs):
        """Score all items for health"""
        self.df = self.health_scorer.score_dataframe(df)
        logger.info(f"HealthRecommender fitted with {len(self.df)} items")
    
    def recommend(self, top_k: int = 10, **kwargs) -> list:
        """Recommend healthiest items"""
        healthy_df = self.df[self.df['health_score'] >= self.min_health_score]
        healthy_df = healthy_df.nlargest(top_k, 'health_score')
        
        return [(row['item_id'], float(row['health_score']/100)) for _, row in healthy_df.iterrows()]
    
    def save(self, path: str):
        import pickle
        with open(path, 'wb') as f:
            pickle.dump({'min_health_score': self.min_health_score}, f)
    
    def load(self, path: str):
        import pickle
        with open(path, 'rb') as f:
            data = pickle.load(f)
        self.min_health_score = data['min_health_score']