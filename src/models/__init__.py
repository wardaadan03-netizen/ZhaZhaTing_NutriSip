"""
Complete Hybrid Recommender System
Combines content-based filtering, collaborative filtering, and context-aware rules
"""
import numpy as np
import pandas as pd
from typing import List, Dict, Optional, Tuple, Any
from collections import defaultdict
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import StandardScaler
import pickle
from loguru import logger
from dataclasses import dataclass
import json

@dataclass
class RecommendationResult:
    """Data class for recommendation results"""
    item_id: str
    item_name: str
    category: str
    score: float
    reason: str
    substitutes: Dict[str, str] = None
    health_score: int = 0
    price_pkr: int = 0

class HybridRecommender:
    """
    Hybrid recommender that combines:
    1. Content-based (item features)
    2. Collaborative filtering (user-item interactions)
    3. Context-aware (allergies, age, health goals)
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
        
        self.content_model = None
        self.collab_model = None
        self.item_features = None
        self.item_ids = None
        self.item_metadata = None
        self.similarity_matrix = None
        self.scaler = StandardScaler()
        
        # Cache for recommendations
        self._recommendation_cache = {}
        
        logger.info(f"HybridRecommender initialized with weights: "
                   f"content={content_weight}, collab={collab_weight}, "
                   f"context={context_weight}, popularity={popularity_weight}")
    
    def fit(self, 
            df: pd.DataFrame,
            interaction_matrix: Optional[np.ndarray] = None,
            user_item_matrix: Optional[np.ndarray] = None):
        """
        Fit the recommender system
        
        Args:
            df: DataFrame with item features
            interaction_matrix: User-item interaction matrix (optional)
            user_item_matrix: Alternative user-item matrix
        """
        logger.info("Fitting hybrid recommender...")
        
        # Store item metadata
        self.item_metadata = df.copy()
        self.item_ids = df['item_id'].tolist()
        
        # Create feature matrix for content-based filtering
        self.item_features = self._create_feature_matrix(df)
        
        # Compute similarity matrix
        self.similarity_matrix = cosine_similarity(self.item_features)
        logger.info(f"Similarity matrix shape: {self.similarity_matrix.shape}")
        
        # Initialize collaborative filtering if interaction data provided
        if interaction_matrix is not None:
            self._init_collaborative_filtering(interaction_matrix)
        
        # Compute popularity scores (fallback)
        self._compute_popularity_scores(df)
        
        logger.info("Fitting complete")
    
    def _create_feature_matrix(self, df: pd.DataFrame) -> np.ndarray:
        """Create feature matrix for content-based filtering"""
        
        feature_columns = [
            'health_score', 'calories_per_serving', 'caffeine_mg',
            'sugar_g_per_serving', 'protein_g', 'preparation_time_minutes',
            'price_pkr', 'sweetness_level', 'spiciness_level'
        ]
        
        # Collect available features
        available_features = [col for col in feature_columns if col in df.columns]
        
        if not available_features:
            logger.warning("No numeric features found, using default features")
            # Create default features
            feature_matrix = np.random.rand(len(df), 10)
        else:
            feature_matrix = df[available_features].fillna(0).values
        
        # Normalize features
        feature_matrix = self.scaler.fit_transform(feature_matrix)
        
        # Add categorical features as one-hot encodings
        categorical_cols = ['category', 'cuisine_origin', 'difficulty_level']
        for col in categorical_cols:
            if col in df.columns:
                dummies = pd.get_dummies(df[col], prefix=col)
                cat_features = dummies.fillna(0).values
                # Pad or truncate to match feature matrix size
                if cat_features.shape[1] > 0:
                    feature_matrix = np.hstack([feature_matrix, cat_features])
        
        logger.info(f"Created feature matrix with shape {feature_matrix.shape}")
        return feature_matrix
    
    def _init_collaborative_filtering(self, interaction_matrix: np.ndarray):
        """Initialize collaborative filtering with interaction data"""
        
        # Compute item-item similarity from interactions
        # Handle sparse matrix
        if len(interaction_matrix.shape) == 2:
            self.item_similarity_collab = cosine_similarity(interaction_matrix.T)
        else:
            logger.warning("Invalid interaction matrix shape, skipping collaborative filtering")
            self.item_similarity_collab = self.similarity_matrix
    
    def _compute_popularity_scores(self, df: pd.DataFrame):
        """Compute popularity scores for fallback recommendations"""
        
        # Popularity based on multiple factors
        self.popularity_scores = defaultdict(float)
        
        for idx, row in df.iterrows():
            item_id = row['item_id']
            score = 0.0
            
            # Health score contributes
            if 'health_score' in row and pd.notna(row['health_score']):
                score += row['health_score'] / 100
            
            # Price (lower price = more popular)
            if 'price_pkr' in row and pd.notna(row['price_pkr']):
                score += 1 / (1 + row['price_pkr'] / 1000)
            
            # Preparation time (faster = more popular)
            if 'preparation_time_minutes' in row and pd.notna(row['preparation_time_minutes']):
                score += 1 / (1 + row['preparation_time_minutes'] / 30)
            
            self.popularity_scores[item_id] = score
        
        # Normalize to 0-1 range
        max_score = max(self.popularity_scores.values()) if self.popularity_scores else 1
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
            item_id: Reference item (for item-to-item recommendations)
            user_id: User ID (for personalized recommendations)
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
        
        # Check cache
        cache_key = f"{item_id}_{user_id}_{hash(str(user_preferences))}_{top_k}"
        if cache_key in self._recommendation_cache:
            logger.debug(f"Returning cached recommendations for {cache_key}")
            return self._recommendation_cache[cache_key]
        
        # Get scores from different models
        content_scores = self._get_content_scores(item_id) if item_id else {}
        collab_scores = self._get_collab_scores(user_id) if user_id else {}
        context_scores = self._get_context_scores(user_preferences) if user_preferences else {}
        popularity_scores = dict(self.popularity_scores)
        
        # Combine scores
        combined_scores = defaultdict(float)
        
        for item in self.item_ids:
            score = 0.0
            score += self.content_weight * content_scores.get(item, 0)
            score += self.collab_weight * collab_scores.get(item, 0)
            score += self.context_weight * context_scores.get(item, 0)
            score += self.popularity_weight * popularity_scores.get(item, 0)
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
        for item_id, score in sorted_items:
            item = self.item_metadata[self.item_metadata['item_id'] == item_id]
            if not item.empty:
                item = item.iloc[0]
                
                # Generate reason for recommendation
                reason = self._generate_reason(item_id, content_scores, collab_scores, context_scores)
                
                # Get substitutes if needed
                substitutes = None
                if user_allergies:
                    substitutes = self._get_substitutes(item_id, user_allergies)
                
                result = RecommendationResult(
                    item_id=item_id,
                    item_name=item.get('item_name', 'Unknown'),
                    category=item.get('category', 'Unknown'),
                    score=score,
                    reason=reason,
                    substitutes=substitutes,
                    health_score=int(item.get('health_score', 0)) if pd.notna(item.get('health_score')) else 0,
                    price_pkr=int(item.get('price_pkr', 0)) if pd.notna(item.get('price_pkr')) else 0
                )
                results.append(result)
        
        # Cache results
        self._recommendation_cache[cache_key] = results
        
        # Limit cache size
        if len(self._recommendation_cache) > 1000:
            # Remove oldest 100 entries
            keys_to_remove = list(self._recommendation_cache.keys())[:100]
            for key in keys_to_remove:
                del self._recommendation_cache[key]
        
        return results
    
    def _get_content_scores(self, item_id: str) -> Dict[str, float]:
        """Get content-based similarity scores"""
        
        if item_id not in self.item_ids:
            logger.warning(f"Item {item_id} not found in dataset")
            return {}
        
        idx = self.item_ids.index(item_id)
        sim_scores = self.similarity_matrix[idx]
        
        return {self.item_ids[i]: sim_scores[i] for i in range(len(self.item_ids))}
    
    def _get_collab_scores(self, user_id: str) -> Dict[str, float]:
        """Get collaborative filtering scores"""
        
        if not hasattr(self, 'item_similarity_collab'):
            return {}
        
        # For now, return uniform scores if no user data
        # In production, this would use actual user interaction history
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
                    score += 0.3
            
            # Match by flavor
            if 'preferred_flavors' in user_preferences:
                flavor_cols = ['sweetness_level', 'spiciness_level']
                for col in flavor_cols:
                    if col in item and pd.notna(item[col]):
                        # Assume user preference is a target value
                        target = user_preferences.get(col, 5)
                        diff = abs(item[col] - target) / 10
                        score += 0.1 * (1 - diff)
            
            # Match by health focus
            if 'health_focused' in user_preferences and user_preferences['health_focused']:
                if item.get('health_score', 0) > 70:
                    score += 0.2
            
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
            item = self.item_metadata[self.item_metadata['item_id'] == item_id]
            if item.empty:
                continue
            
            item = item.iloc[0]
            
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
            if max_price and 'price_pkr' in item:
                try:
                    price = float(item['price_pkr']) if pd.notna(item['price_pkr']) else float('inf')
                    if price > max_price:
                        continue
                except (ValueError, TypeError):
                    pass
            
            # Check min health score
            if min_health_score and 'health_score' in item:
                try:
                    health = float(item['health_score']) if pd.notna(item['health_score']) else 0
                    if health < min_health_score:
                        continue
                except (ValueError, TypeError):
                    pass
            
            # Check exclude items
            if exclude_items and item_id in exclude_items:
                continue
            
            filtered[item_id] = score
        
        return filtered
    
    def _generate_reason(self, 
                         item_id: str, 
                         content_scores: Dict,
                         collab_scores: Dict,
                         context_scores: Dict) -> str:
        """Generate human-readable reason for recommendation"""
        
        reasons = []
        
        if content_scores.get(item_id, 0) > 0.7:
            reasons.append("similar to your taste profile")
        
        if collab_scores.get(item_id, 0) > 0.7:
            reasons.append("liked by people with similar tastes")
        
        if context_scores.get(item_id, 0) > 0.7:
            reasons.append("matches your preferences")
        
        if not reasons:
            # Fallback to popularity or health
            item = self.item_metadata[self.item_metadata['item_id'] == item_id]
            if not item.empty:
                item = item.iloc[0]
                if item.get('health_score', 0) > 70:
                    reasons.append("highly rated for health benefits")
                else:
                    reasons.append("popular choice")
        
        return f"Recommended because {reasons[0]}" if reasons else "Recommended for you"
    
    def _get_substitutes(self, item_id: str, allergies: List[str]) -> Dict[str, str]:
        """Get substitute recommendations for allergens"""
        
        substitutes = {}
        item = self.item_metadata[self.item_metadata['item_id'] == item_id]
        
        if item.empty:
            return substitutes
        
        item = item.iloc[0]
        
        substitute_map = {
            'dairy': {
                'milk': 'oat milk',
                'cream': 'coconut cream',
                'butter': 'vegan butter',
                'yogurt': 'coconut yogurt'
            },
            'nuts': {
                'almonds': 'sunflower seeds',
                'walnuts': 'pumpkin seeds',
                'cashews': 'roasted chickpeas'
            },
            'gluten': {
                'wheat flour': 'rice flour',
                'soy sauce': 'coconut aminos'
            }
        }
        
        for allergy in allergies:
            if allergy in substitute_map:
                # Find which ingredient might be problematic
                for original, substitute in substitute_map[allergy].items():
                    if original in str(item.get('ingredients_list', '')).lower():
                        substitutes[allergy] = f"Replace {original} with {substitute}"
                        break
                
                if allergy not in substitutes:
                    substitutes[allergy] = f"Choose {allergy}-free version"
        
        return substitutes if substitutes else None
    
    def recommend_random(self, top_k: int = 10) -> List[RecommendationResult]:
        """Get random recommendations (for cold start)"""
        
        random_items = np.random.choice(self.item_ids, min(top_k, len(self.item_ids)), replace=False)
        
        results = []
        for item_id in random_items:
            item = self.item_metadata[self.item_metadata['item_id'] == item_id]
            if not item.empty:
                item = item.iloc[0]
                result = RecommendationResult(
                    item_id=item_id,
                    item_name=item.get('item_name', 'Unknown'),
                    category=item.get('category', 'Unknown'),
                    score=0.5,
                    reason="Random recommendation",
                    health_score=int(item.get('health_score', 0)) if pd.notna(item.get('health_score')) else 0,
                    price_pkr=int(item.get('price_pkr', 0)) if pd.notna(item.get('price_pkr')) else 0
                )
                results.append(result)
        
        return results
    
    def save_model(self, path: str = "models/trained/hybrid_recommender.pkl"):
        """Save the trained model to disk"""
        
        model_data = {
            'content_weight': self.content_weight,
            'collab_weight': self.collab_weight,
            'context_weight': self.context_weight,
            'popularity_weight': self.popularity_weight,
            'item_features': self.item_features,
            'item_ids': self.item_ids,
            'similarity_matrix': self.similarity_matrix,
            'popularity_scores': dict(self.popularity_scores),
            'scaler': self.scaler
        }
        
        with open(path, 'wb') as f:
            pickle.dump(model_data, f)
        
        logger.info(f"Model saved to {path}")
    
    def load_model(self, path: str = "models/trained/hybrid_recommender.pkl"):
        """Load a trained model from disk"""
        
        with open(path, 'rb') as f:
            model_data = pickle.load(f)
        
        self.content_weight = model_data['content_weight']
        self.collab_weight = model_data['collab_weight']
        self.context_weight = model_data['context_weight']
        self.popularity_weight = model_data['popularity_weight']
        self.item_features = model_data['item_features']
        self.item_ids = model_data['item_ids']
        self.similarity_matrix = model_data['similarity_matrix']
        self.popularity_scores = defaultdict(float, model_data['popularity_scores'])
        self.scaler = model_data['scaler']
        
        logger.info(f"Model loaded from {path}")


# Convenience function for quick recommendations
def quick_recommend(item_name: str = None, top_k: int = 5) -> List[RecommendationResult]:
    """Quick recommendation function for prototyping"""
    from src.data.loader import quick_load
    
    df = quick_load(sample_size=1000)
    recommender = HybridRecommender()
    recommender.fit(df)
    
    if item_name:
        # Find item ID by name
        item_row = df[df['item_name'].str.contains(item_name, case=False)]
        if not item_row.empty:
            item_id = item_row.iloc[0]['item_id']
            return recommender.recommend(item_id=item_id, top_k=top_k)
    
    return recommender.recommend_random(top_k=top_k)


if __name__ == "__main__":
    # Test the recommender
    from src.data.loader import DataLoader
    
    loader = DataLoader()
    df = loader.load_dataset(sample_size=5000)
    
    recommender = HybridRecommender()
    recommender.fit(df)
    
    # Test with different scenarios
    print("\n" + "="*50)
    print("TESTING RECOMMENDATIONS")
    print("="*50)
    
    # 1. Item-based recommendations
    print("\n1. Similar to 'Classic Chicken Corn Soup':")
    results = recommender.recommend(item_id='SOUP001', top_k=5)
    for r in results:
        print(f"   - {r.item_name} ({r.category}) - Score: {r.score:.2f} - {r.reason}")
    
    # 2. With allergies
    print("\n2. Dairy-free recommendations:")
    results = recommender.recommend(user_allergies=['dairy'], top_k=5)
    for r in results:
        print(f"   - {r.item_name} - Dairy-free: {r.substitutes if r.substitutes else 'Yes'}")
    
    # 3. With health filter
    print("\n3. Healthy recommendations (health score > 80):")
    results = recommender.recommend(min_health_score=80, top_k=5)
    for r in results:
        print(f"   - {r.item_name} - Health Score: {r.health_score}")
    
    # 4. With preferences
    print("\n4. Based on preferences (Sweet, Coffee):")
    preferences = {
        'preferred_categories': ['Coffee', 'Tea'],
        'sweetness_level': 7,
        'health_focused': False
    }
    results = recommender.recommend(user_preferences=preferences, top_k=5)
    for r in results:
        print(f"   - {r.item_name} ({r.category}) - Score: {r.score:.2f}")