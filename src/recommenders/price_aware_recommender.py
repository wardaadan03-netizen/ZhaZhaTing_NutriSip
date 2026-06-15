"""
Price Aware Recommender - Recommends based on budget constraints
"""
import pandas as pd
from src.recommenders.base_recommender import BaseRecommender
from loguru import logger

class PriceAwareRecommender(BaseRecommender):
    """Recommender that respects budget constraints"""
    
    def __init__(self):
        self.df = None
    
    def fit(self, df: pd.DataFrame, **kwargs):
        """Store dataframe"""
        self.df = df.copy()
        logger.info(f"PriceAwareRecommender fitted with {len(self.df)} items")
    
    def recommend(self, budget: int, top_k: int = 10, **kwargs) -> list:
        """Recommend items within budget"""
        budget_df = self.df[self.df['price_pkr'] <= budget]
        
        if 'health_score' in budget_df.columns:
            budget_df = budget_df.nlargest(top_k, 'health_score')
        else:
            budget_df = budget_df.head(top_k)
        
        return [(row['item_id'], 1.0 - (row['price_pkr'] / budget)) for _, row in budget_df.iterrows()]
    
    def save(self, path: str):
        import pickle
        with open(path, 'wb') as f:
            pickle.dump({}, f)
    
    def load(self, path: str):
        pass