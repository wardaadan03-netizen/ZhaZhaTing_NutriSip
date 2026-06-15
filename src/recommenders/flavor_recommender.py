"""
Flavor Recommender - Recommends based on flavor similarity
"""
import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from src.features.flavor_extractor import FlavorExtractor
from src.recommenders.base_recommender import BaseRecommender
from loguru import logger

class FlavorRecommender(BaseRecommender):
    """Recommender based on flavor profile similarity"""
    
    def __init__(self):
        self.flavor_extractor = FlavorExtractor()
        self.flavor_vectors = None
        self.item_ids = None
        self.item_metadata = None
    
    def fit(self, df: pd.DataFrame, **kwargs):
        """Extract flavor vectors from items"""
        self.item_ids = df['item_id'].tolist()
        self.item_metadata = df[['item_id', 'item_name', 'category']].copy()
        
        # Extract flavor vectors from flavor notes
        flavor_texts = df['flavor_notes'].fillna('').tolist()
        self.flavor_vectors = self.flavor_extractor.extract_from_text(flavor_texts, fit=True)
        
        logger.info(f"FlavorRecommender fitted with {len(self.item_ids)} items")
    
    def recommend(self, item_id: str = None, flavor_profile: str = None, top_k: int = 10) -> list:
        """Recommend items by flavor similarity"""
        if item_id:
            idx = self.item_ids.index(item_id)
            query_vector = self.flavor_vectors[idx].reshape(1, -1)
        elif flavor_profile:
            query_vector = self.flavor_extractor.extract_from_text([flavor_profile], fit=False)
        else:
            raise ValueError("Either item_id or flavor_profile required")
        
        similarities = cosine_similarity(query_vector, self.flavor_vectors)[0]
        top_indices = np.argsort(similarities)[::-1][:top_k+1]
        
        results = []
        for i in top_indices:
            if item_id and self.item_ids[i] == item_id:
                continue
            results.append((self.item_ids[i], float(similarities[i])))
        
        return results[:top_k]
    
    def save(self, path: str):
        import pickle
        with open(path, 'wb') as f:
            pickle.dump({
                'flavor_vectors': self.flavor_vectors,
                'item_ids': self.item_ids,
                'item_metadata': self.item_metadata
            }, f)
    
    def load(self, path: str):
        import pickle
        with open(path, 'rb') as f:
            data = pickle.load(f)
        self.flavor_vectors = data['flavor_vectors']
        self.item_ids = data['item_ids']
        self.item_metadata = data['item_metadata']