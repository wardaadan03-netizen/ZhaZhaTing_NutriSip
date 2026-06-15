"""
Hybrid Recommender Module - Combines multiple recommendation strategies
"""
import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import StandardScaler
from typing import List, Dict, Optional, Tuple, Any
from collections import defaultdict
from dataclasses import dataclass
import pickle
from loguru import logger

@dataclass
class RecommendationResult:
    """Data class for recommendation results"""
    item_id: str
    item_name: str
    category: str
    score: float
    reason: str
    substitutes: Optional[Dict[str, str]] = None
    health_score: int = 0
    price_pkr: int = 0
    cuisine_origin: str = ""

class HybridRecommender:
    """
    Hybrid recommender combining:
    1. Content-based filtering (item features)
    2. Collaborative filtering (user interactions)
    3. Context-aware filtering (allergies, age, health)
    4. Popularity-based (fallback)
    """
    
    def __init__(self, 
                 content_weight: float = 0.4,
                 collab_weight: float = 0.3,
                 context_weight: float = 0.2,
                 popularity_weight: float = 0.1):
        """
        Initialize hybrid recommender
        
        Args:
            content_weight: Weight for content-based similarity
            collab_weight: Weight for collaborative filtering
            context_weight: Weight for context-aware filtering
            popularity_weight: Weight for popularity score
        """
        self.content_weight = content_weight
        self.collab_weight = collab_weight
        self.context_weight = context_weight
        self.popularity_weight = popularity_weight
        
        self.feature_matrix = None
        self.similarity_matrix = None
        self.item_ids = None
        self.item_metadata = None
        self.scaler = StandardScaler()
        self.popularity_scores = {}
        self.fitted = False
        
        # Cache for recommendations
        self._cache = {}
        
        logger.info(f"HybridRecommender initialized with weights: "
                   f"content={content_weight}, collab={collab_weight}, "
                   f"context={context_weight}, popularity={popularity_weight}")
    
    def fit(self, df: pd.DataFrame):
        """
        Fit the recommender on item data
        
        Args:
            df: DataFrame with item features and metadata
        """
        logger.info("Fitting HybridRecommender...")
        
        # Store item metadata
        self.item_metadata = df.copy()
        self.item_ids = df['item_id'].tolist()
        
        # Create feature matrix for content-based filtering
        self.feature_matrix = self._create_feature_matrix(df)
        
        # Compute similarity matrix
        self.similarity_matrix = cosine_similarity(self.feature_matrix)
        logger.info(f"Similarity matrix shape: {self.similarity_matrix.shape}")
        
        # Compute popularity scores (fallback)
        self._compute_popularity_scores(df)
        
        self.fitted = True
        logger.info(f"HybridRecommender fitted with {len(self.item_ids)} items")
    
    def _create_feature_matrix(self, df: pd.DataFrame) -> np.ndarray:
        """Create feature matrix for content-based filtering"""
        
        # Numerical features
        numerical_features = [
            'health_score', 'calories_per_serving', 'sugar_g_per_serving',
            'protein_g', 'caffeine_mg', 'price_pkr', 'preparation_time_minutes'
        ]
        
        available_num = [col for col in numerical_features if col in df.columns]
        
        if not available_num:
            logger.warning("No numerical features found, using default")
            feature_matrix = np.random.rand(len(df), 10)
        else:
            feature_matrix = df[available_num].fillna(0).values
            feature_matrix = self.scaler.fit_transform(feature_matrix)
        
        # Add categorical features (one-hot encoding)
        categorical_features = ['category', 'difficulty_level']
        for col in categorical_features:
            if col in df.columns:
                dummies = pd.get_dummies(df[col], prefix=col)
                cat_features = dummies.fillna(0).values
                if cat_features.shape[1] > 0:
                    feature_matrix = np.hstack([feature_matrix, cat_features])
        
        logger.info(f"Feature matrix shape: {feature_matrix.shape}")
        return feature_matrix
    
    def _compute_popularity_scores(self, df: pd.DataFrame):
        """Compute popularity scores for fallback recommendations"""
        
        for idx, row in df.iterrows():
            item_id = row['item_id']
            score = 0.0
            
            # Health score contributes
            if 'health_score' in row and pd.notna(row['health_score']):
                score += row['health_score'] / 100 * 0.5
            
            # Lower price = more popular
            if 'price_pkr' in row and pd.notna(row['price_pkr']):
                score += 1 / (1 + row['price_pkr'] / 1000) * 0.3
            
            # Faster prep = more popular
            if 'preparation_time_minutes' in row and pd.notna(row['preparation_time_minutes']):
                score += 1 / (1 + row['preparation_time_minutes'] / 30) * 0.2
            
            self.popularity_scores[item_id] = score
        
        # Normalize to 0-1
        if self.popularity_scores:
            max_score = max(self.popularity_scores.values())
            if max_score > 0:
                for item_id in self.popularity_scores:
                    self.popularity_scores[item_id] /= max_score
    
    def recommend(self,
                  item_id: Optional[str] = None,
                  user_id: Optional[str] = None,
                  user_preferences: Optional[Dict] = None,
                  user_allergies: List[str] = None,
                  age_group: Optional[str] = None,
                  max_price: Optional[int] = None,
                  min_health_score: Optional[int] = None,
                  top_k: int = 10,
                  exclude_items: List[str] = None) -> List[RecommendationResult]:
        """
        Get hybrid recommendations
        
        Args:
            item_id: Reference item for item-to-item recommendations
            user_id: User ID for personalized recommendations
            user_preferences: Dictionary of user preferences
            user_allergies: List of allergies to avoid
            age_group: Age group for filtering
            max_price: Maximum price filter
            min_health_score: Minimum health score filter
            top_k: Number of recommendations to return
            exclude_items: Items to exclude from recommendations
            
        Returns:
            List of RecommendationResult objects
        """
        if not self.fitted:
            raise ValueError("Recommender not fitted. Call fit() first.")
        
        # Check cache
        cache_key = self._get_cache_key(item_id, user_id, user_preferences, 
                                        user_allergies, age_group, max_price, 
                                        min_health_score, top_k)
        if cache_key in self._cache:
            logger.debug("Returning cached recommendations")
            return self._cache[cache_key]
        
        # Initialize scores
        combined_scores = defaultdict(float)
        
        # 1. Content-based scores (if item_id provided)
        if item_id and item_id in self.item_ids:
            content_scores = self._get_content_scores(item_id)
            for item, score in content_scores.items():
                combined_scores[item] += self.content_weight * score
        
        # 2. Collaborative scores (if user_id provided)
        if user_id:
            collab_scores = self._get_collab_scores(user_id)
            for item, score in collab_scores.items():
                combined_scores[item] += self.collab_weight * score
        
        # 3. Context-aware scores (if preferences provided)
        if user_preferences:
            context_scores = self._get_context_scores(user_preferences)
            for item, score in context_scores.items():
                combined_scores[item] += self.context_weight * score
        
        # 4. Popularity scores (fallback for cold start)
        for item, score in self.popularity_scores.items():
            combined_scores[item] += self.popularity_weight * score
        
        # If no scores were added (cold start), use popularity only
        if not combined_scores:
            for item, score in self.popularity_scores.items():
                combined_scores[item] = score
        
        # Apply filters
        filtered_scores = self._apply_filters(
            combined_scores,
            user_allergies=user_allergies,
            age_group=age_group,
            max_price=max_price,
            min_health_score=min_health_score,
            exclude_items=exclude_items
        )
        
        # Sort and get top_k
        sorted_items = sorted(filtered_scores.items(), key=lambda x: x[1], reverse=True)[:top_k]
        
        # Create result objects
        results = []
        for rec_item_id, score in sorted_items:
            item = self._get_item_by_id(rec_item_id)
            if item is not None:
                reason = self._generate_reason(rec_item_id, content_scores if item_id else {},
                                               context_scores if user_preferences else {})
                
                result = RecommendationResult(
                    item_id=rec_item_id,
                    item_name=item.get('item_name', 'Unknown'),
                    category=item.get('category', 'Unknown'),
                    score=score,
                    reason=reason,
                    health_score=int(item.get('health_score', 0)) if pd.notna(item.get('health_score')) else 0,
                    price_pkr=int(item.get('price_pkr', 0)) if pd.notna(item.get('price_pkr')) else 0,
                    cuisine_origin=item.get('cuisine_origin', '')
                )
                results.append(result)
        
        # Cache results (limit cache size)
        self._cache[cache_key] = results
        if len(self._cache) > 1000:
            # Remove oldest 100 entries
            keys_to_remove = list(self._cache.keys())[:100]
            for key in keys_to_remove:
                del self._cache[key]
        
        return results
    
    def _get_content_scores(self, item_id: str) -> Dict[str, float]:
        """Get content-based similarity scores"""
        if item_id not in self.item_ids:
            return {}
        
        idx = self.item_ids.index(item_id)
        sim_scores = self.similarity_matrix[idx]
        
        return {self.item_ids[i]: sim_scores[i] for i in range(len(self.item_ids))}
    
    def _get_collab_scores(self, user_id: str) -> Dict[str, float]:
        """
        Get collaborative filtering scores
        In production, this would use actual user interaction data
        """
        # For now, return neutral scores
        # In real implementation, you would have a user-item matrix
        return {item_id: 0.5 for item_id in self.item_ids}
    
    def _get_context_scores(self, user_preferences: Dict) -> Dict[str, float]:
        """Get context-aware scores based on user preferences"""
        scores = defaultdict(float)
        
        if not user_preferences:
            return scores
        
        for idx, item in self.item_metadata.iterrows():
            item_id = item['item_id']
            score = 0.0
            
            # Match by category
            if 'preferred_categories' in user_preferences:
                if item.get('category') in user_preferences['preferred_categories']:
                    score += 0.4
            
            # Match by cuisine
            if 'preferred_cuisines' in user_preferences:
                if item.get('cuisine_origin') in user_preferences['preferred_cuisines']:
                    score += 0.3
            
            # Match by max price
            if 'max_price' in user_preferences:
                price = item.get('price_pkr', 0)
                max_price = user_preferences['max_price']
                if price <= max_price:
                    score += 0.2 * (1 - price / max_price)
            
            # Health focus
            if user_preferences.get('health_focused', False):
                health = item.get('health_score', 0)
                if health >= 70:
                    score += 0.1 * (health / 100)
            
            scores[item_id] = min(score, 1.0)
        
        return scores
    
    def _apply_filters(self,
                       scores: Dict[str, float],
                       user_allergies: List[str] = None,
                       age_group: str = None,
                       max_price: int = None,
                       min_health_score: int = None,
                       exclude_items: List[str] = None) -> Dict[str, float]:
        """Apply filters to recommendation scores"""
        
        filtered = {}
        
        for item_id, score in scores.items():
            item = self._get_item_by_id(item_id)
            if item is None:
                continue
            
            # Check allergies
            if user_allergies:
                skip = False
                for allergy in user_allergies:
                    col_name = f'contains_{allergy}'
                    if col_name in item and str(item[col_name]).lower() == 'yes':
                        skip = True
                        break
                if skip:
                    continue
            
            # Check age group
            if age_group:
                col_name = f'suitable_for_{age_group}'
                if col_name in item and str(item[col_name]).lower() == 'no':
                    continue
            
            # Check max price
            if max_price:
                price = item.get('price_pkr', 0)
                if pd.notna(price) and price > max_price:
                    continue
            
            # Check min health score
            if min_health_score:
                health = item.get('health_score', 0)
                if pd.notna(health) and health < min_health_score:
                    continue
            
            # Check exclude items
            if exclude_items and item_id in exclude_items:
                continue
            
            filtered[item_id] = score
        
        return filtered
    
    def _generate_reason(self, item_id: str, content_scores: Dict, context_scores: Dict) -> str:
        """Generate human-readable reason for recommendation"""
        
        reasons = []
        
        if content_scores.get(item_id, 0) > 0.7:
            reasons.append("similar to your taste")
        
        if context_scores.get(item_id, 0) > 0.7:
            reasons.append("matches your preferences")
        
        if not reasons:
            item = self._get_item_by_id(item_id)
            if item and item.get('health_score', 0) >= 80:
                reasons.append("highly rated for health benefits")
            elif item and item.get('price_pkr', 0) < 300:
                reasons.append("budget-friendly option")
            else:
                reasons.append("popular choice")
        
        return f"Recommended because {reasons[0]}"
    
    def _get_item_by_id(self, item_id: str) -> Optional[pd.Series]:
        """Get item metadata by ID"""
        if self.item_metadata is None:
            return None
        
        item = self.item_metadata[self.item_metadata['item_id'] == item_id]
        if item.empty:
            return None
        return item.iloc[0]
    
    def _get_cache_key(self, *args) -> str:
        """Generate cache key from arguments"""
        import hashlib
        key_str = str(args)
        return hashlib.md5(key_str.encode()).hexdigest()
    
    def recommend_random(self, top_k: int = 10) -> List[RecommendationResult]:
        """Get random recommendations (for cold start)"""
        if not self.fitted:
            raise ValueError("Recommender not fitted. Call fit() first.")
        
        random_indices = np.random.choice(len(self.item_ids), min(top_k, len(self.item_ids)), replace=False)
        
        results = []
        for idx in random_indices:
            item = self.item_metadata.iloc[idx]
            results.append(RecommendationResult(
                item_id=item['item_id'],
                item_name=item.get('item_name', 'Unknown'),
                category=item.get('category', 'Unknown'),
                score=0.5,
                reason="Random recommendation",
                health_score=int(item.get('health_score', 0)) if pd.notna(item.get('health_score')) else 0,
                price_pkr=int(item.get('price_pkr', 0)) if pd.notna(item.get('price_pkr')) else 0
            ))
        
        return results
    
    def save_model(self, path: str = "models/trained/hybrid_recommender.pkl"):
        """Save the trained model to disk"""
        model_data = {
            'content_weight': self.content_weight,
            'collab_weight': self.collab_weight,
            'context_weight': self.context_weight,
            'popularity_weight': self.popularity_weight,
            'feature_matrix': self.feature_matrix,
            'similarity_matrix': self.similarity_matrix,
            'item_ids': self.item_ids,
            'item_metadata': self.item_metadata,
            'scaler': self.scaler,
            'popularity_scores': self.popularity_scores,
            'fitted': self.fitted
        }
        
        import pickle
        with open(path, 'wb') as f:
            pickle.dump(model_data, f)
        
        logger.info(f"Model saved to {path}")
    
    def load_model(self, path: str = "models/trained/hybrid_recommender.pkl"):
        """Load a trained model from disk"""
        import pickle
        with open(path, 'rb') as f:
            model_data = pickle.load(f)
        
        self.content_weight = model_data['content_weight']
        self.collab_weight = model_data['collab_weight']
        self.context_weight = model_data['context_weight']
        self.popularity_weight = model_data['popularity_weight']
        self.feature_matrix = model_data['feature_matrix']
        self.similarity_matrix = model_data['similarity_matrix']
        self.item_ids = model_data['item_ids']
        self.item_metadata = model_data['item_metadata']
        self.scaler = model_data['scaler']
        self.popularity_scores = model_data['popularity_scores']
        self.fitted = model_data['fitted']
        
        logger.info(f"Model loaded from {path}")


if __name__ == "__main__":
    # Test the recommender
    from src.data.loader import DataLoader
    
    print("Testing HybridRecommender...")
    
    # Load data
    loader = DataLoader()
    df = loader.load_dataset(sample_size=1000)
    
    # Create and fit recommender
    recommender = HybridRecommender()
    recommender.fit(df)
    
    # Test recommendation
    if len(df) > 0:
        test_item_id = df.iloc[0]['item_id']
        print(f"\nRecommendations for: {df.iloc[0]['item_name']}")
        
        recommendations = recommender.recommend(item_id=test_item_id, top_k=5)
        
        for i, rec in enumerate(recommendations):
            print(f"  {i+1}. {rec.item_name} ({rec.category}) - Score: {rec.score:.3f} - {rec.reason}")
    
    print("\n✅ HybridRecommender test complete!")