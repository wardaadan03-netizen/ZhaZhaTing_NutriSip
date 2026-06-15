"""
Age Appropriate Recommender - Filters by age group
"""
import pandas as pd
from src.features.age_group_encoder import AgeGroupEncoder
from src.recommenders.base_recommender import BaseRecommender
from loguru import logger

class AgeAppropriateRecommender(BaseRecommender):
    """Recommender that filters by age appropriateness"""
    
    def __init__(self):
        self.age_encoder = AgeGroupEncoder()
        self.df = None
    
    def fit(self, df: pd.DataFrame, **kwargs):
        """Encode age suitability"""
        self.df = self.age_encoder.encode_age_suitability(df)
        logger.info(f"AgeAppropriateRecommender fitted with {len(self.df)} items")
    
    def recommend(self, age_group: str, top_k: int = 10, **kwargs) -> list:
        """Recommend items suitable for age group"""
        suitable_df = self.age_encoder.filter_by_age(self.df, age_group)
        
        if 'health_score' in suitable_df.columns:
            suitable_df = suitable_df.nlargest(top_k, 'health_score')
        else:
            suitable_df = suitable_df.head(top_k)
        
        return [(row['item_id'], 1.0) for _, row in suitable_df.iterrows()]
    
    def save(self, path: str):
        import pickle
        with open(path, 'wb') as f:
            pickle.dump({}, f)
    
    def load(self, path: str):
        pass