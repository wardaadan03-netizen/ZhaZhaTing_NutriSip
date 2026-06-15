"""
Content-Based Recommender - Recommends items based on feature similarity
"""
import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import StandardScaler
from typing import List, Dict, Optional, Tuple, Any
import pickle
from loguru import logger

class ContentBasedRecommender:
    """
    Content-based recommender using item features
    Finds similar items based on feature vectors
    """
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize content-based recommender
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
        self.feature_matrix = None
        self.similarity_matrix = None
        self.item_ids = None
        self.item_metadata = None
        self.scaler = StandardScaler()
        self.fitted = False
    
    def fit(self, df: pd.DataFrame, feature_cols: List[str] = None):
        """
        Fit the recommender on item features
        
        Args:
            df: DataFrame with item features
            feature_cols: List of feature column names to use
        """
        logger.info("Fitting ContentBasedRecommender...")
        
        # Default feature columns
        if feature_cols is None:
            feature_cols = [
                'health_score', 'calories_per_serving', 'sugar_g_per_serving',
                'protein_g', 'caffeine_mg', 'price_pkr', 'preparation_time_minutes'
            ]
        
        # Use only available columns
        available_cols = [col for col in feature_cols if col in df.columns]
        
        if not available_cols:
            logger.warning("No feature columns found, using default numeric columns")
            available_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        
        # Create feature matrix
        self.feature_matrix = df[available_cols].fillna(0).values
        
        # Scale features
        self.feature_matrix = self.scaler.fit_transform(self.feature_matrix)
        
        # Store metadata
        self.item_ids = df['item_id'].tolist()
        self.item_metadata = df[['item_id', 'item_name', 'category', 'health_score', 'price_pkr']].copy()
        
        # Compute similarity matrix
        self.similarity_matrix = cosine_similarity(self.feature_matrix)
        
        self.fitted = True
        logger.info(f"ContentBasedRecommender fitted with {len(self.item_ids)} items, "
                   f"{len(available_cols)} features")
    
    def recommend(self, item_id: str, top_k: int = 10) -> List[Tuple[str, float, str]]:
        """
        Recommend items similar to the given item
        
        Args:
            item_id: ID of the reference item
            top_k: Number of recommendations to return
            
        Returns:
            List of tuples (item_id, similarity_score, item_name)
        """
        if not self.fitted:
            raise ValueError("Model not fitted. Call fit() first.")
        
        if item_id not in self.item_ids:
            logger.warning(f"Item {item_id} not found in dataset")
            return []
        
        # Find index of the item
        idx = self.item_ids.index(item_id)
        
        # Get similarity scores
        sim_scores = list(enumerate(self.similarity_matrix[idx]))
        
        # Sort by similarity (descending), exclude self
        sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
        sim_scores = sim_scores[1:top_k+1]
        
        # Build results
        results = []
        for i, score in sim_scores:
            item = self.item_metadata.iloc[i]
            results.append((
                item['item_id'],
                float(score),
                item['item_name']
            ))
        
        return results
    
    def recommend_by_features(self, feature_vector: np.ndarray, top_k: int = 10) -> List[Tuple[str, float, str]]:
        """
        Recommend items based on a feature vector
        
        Args:
            feature_vector: Feature vector to compare against
            top_k: Number of recommendations to return
            
        Returns:
            List of tuples (item_id, similarity_score, item_name)
        """
        if not self.fitted:
            raise ValueError("Model not fitted. Call fit() first.")
        
        # Ensure feature vector has same dimensions
        if feature_vector.shape[1] != self.feature_matrix.shape[1]:
            logger.warning(f"Feature vector dimension mismatch: {feature_vector.shape[1]} vs {self.feature_matrix.shape[1]}")
            return []
        
        # Compute similarities
        similarities = cosine_similarity(feature_vector, self.feature_matrix)[0]
        
        # Get top_k indices
        top_indices = np.argsort(similarities)[::-1][:top_k]
        
        # Build results
        results = []
        for idx in top_indices:
            item = self.item_metadata.iloc[idx]
            results.append((
                item['item_id'],
                float(similarities[idx]),
                item['item_name']
            ))
        
        return results
    
    def get_similarity_matrix(self) -> np.ndarray:
        """Get the item similarity matrix"""
        if not self.fitted:
            raise ValueError("Model not fitted. Call fit() first.")
        return self.similarity_matrix
    
    def get_item_features(self, item_id: str) -> Optional[np.ndarray]:
        """Get feature vector for a specific item"""
        if not self.fitted:
            raise ValueError("Model not fitted. Call fit() first.")
        
        if item_id not in self.item_ids:
            return None
        
        idx = self.item_ids.index(item_id)
        return self.feature_matrix[idx]
    
    def save(self, path: str = "models/trained/content_based.pkl"):
        """Save the model to disk"""
        if not self.fitted:
            logger.warning("Model not fitted, nothing to save")
            return
        
        model_data = {
            'feature_matrix': self.feature_matrix,
            'similarity_matrix': self.similarity_matrix,
            'item_ids': self.item_ids,
            'item_metadata': self.item_metadata,
            'scaler': self.scaler,
            'fitted': self.fitted
        }
        
        with open(path, 'wb') as f:
            pickle.dump(model_data, f)
        
        logger.info(f"ContentBasedRecommender saved to {path}")
    
    def load(self, path: str = "models/trained/content_based.pkl"):
        """Load the model from disk"""
        with open(path, 'rb') as f:
            model_data = pickle.load(f)
        
        self.feature_matrix = model_data['feature_matrix']
        self.similarity_matrix = model_data['similarity_matrix']
        self.item_ids = model_data['item_ids']
        self.item_metadata = model_data['item_metadata']
        self.scaler = model_data['scaler']
        self.fitted = model_data['fitted']
        
        logger.info(f"ContentBasedRecommender loaded from {path}")


if __name__ == "__main__":
    # Test the recommender
    from src.data.loader import DataLoader
    
    print("Testing ContentBasedRecommender...")
    
    # Load data
    loader = DataLoader()
    df = loader.load_dataset(sample_size=500)
    
    # Create and fit recommender
    recommender = ContentBasedRecommender()
    recommender.fit(df)
    
    # Test recommendation
    if len(df) > 0:
        test_item_id = df.iloc[0]['item_id']
        test_item_name = df.iloc[0]['item_name']
        print(f"\nRecommendations for: {test_item_name}")
        
        recommendations = recommender.recommend(test_item_id, top_k=5)
        
        for i, (item_id, score, name) in enumerate(recommendations):
            print(f"  {i+1}. {name} - Similarity: {score:.3f}")
    
    print("\n✅ ContentBasedRecommender test complete!")