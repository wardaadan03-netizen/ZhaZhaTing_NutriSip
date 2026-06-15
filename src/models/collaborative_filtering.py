"""
Collaborative Filtering Recommender - Uses user-item interactions
"""
import numpy as np
import pandas as pd
from sklearn.decomposition import TruncatedSVD
from sklearn.metrics.pairwise import cosine_similarity
from typing import List, Dict, Optional, Tuple
from loguru import logger
import pickle

class CollaborativeFiltering:
    """
    Collaborative filtering using matrix factorization (SVD)
    """
    
    def __init__(self, n_factors: int = 50, n_epochs: int = 20, lr: float = 0.01, reg: float = 0.02):
        self.n_factors = n_factors
        self.n_epochs = n_epochs
        self.lr = lr
        self.reg = reg
        self.user_factors = None
        self.item_factors = None
        self.user_ids = None
        self.item_ids = None
        self.fitted = False
    
    def fit(self, interaction_matrix: np.ndarray, user_ids: List[str], item_ids: List[str]):
        """Fit the model using SGD matrix factorization"""
        n_users, n_items = interaction_matrix.shape
        self.user_ids = user_ids
        self.item_ids = item_ids
        
        # Initialize factors
        np.random.seed(42)
        self.user_factors = np.random.normal(0, 0.1, (n_users, self.n_factors))
        self.item_factors = np.random.normal(0, 0.1, (n_items, self.n_factors))
        
        # SGD training
        for epoch in range(self.n_epochs):
            total_error = 0
            for u in range(n_users):
                for i in range(n_items):
                    if interaction_matrix[u, i] > 0:
                        pred = np.dot(self.user_factors[u], self.item_factors[i])
                        error = interaction_matrix[u, i] - pred
                        total_error += error ** 2
                        
                        # Update factors
                        self.user_factors[u] += self.lr * (error * self.item_factors[i] - self.reg * self.user_factors[u])
                        self.item_factors[i] += self.lr * (error * self.user_factors[u] - self.reg * self.item_factors[i])
            
            if epoch % 5 == 0:
                logger.info(f"Epoch {epoch}, RMSE: {np.sqrt(total_error / np.sum(interaction_matrix > 0)):.4f}")
        
        self.fitted = True
        logger.info("CollaborativeFiltering fitted")
    
    def recommend(self, user_id: str, top_k: int = 10) -> List[Tuple[str, float]]:
        """Recommend items for a user"""
        if not self.fitted:
            raise ValueError("Model not fitted")
        
        if user_id not in self.user_ids:
            return []
        
        u_idx = self.user_ids.index(user_id)
        scores = np.dot(self.user_factors[u_idx], self.item_factors.T)
        
        top_indices = np.argsort(scores)[::-1][:top_k]
        return [(self.item_ids[i], float(scores[i])) for i in top_indices]
    
    def save(self, path: str = "models/trained/collaborative.pkl"):
        """Save model"""
        with open(path, 'wb') as f:
            pickle.dump({
                'user_factors': self.user_factors,
                'item_factors': self.item_factors,
                'user_ids': self.user_ids,
                'item_ids': self.item_ids,
                'n_factors': self.n_factors,
                'fitted': self.fitted
            }, f)
    
    def load(self, path: str = "models/trained/collaborative.pkl"):
        """Load model"""
        with open(path, 'rb') as f:
            data = pickle.load(f)
        self.user_factors = data['user_factors']
        self.item_factors = data['item_factors']
        self.user_ids = data['user_ids']
        self.item_ids = data['item_ids']
        self.n_factors = data['n_factors']
        self.fitted = data['fitted']