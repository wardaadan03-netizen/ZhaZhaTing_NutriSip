"""
Flavor Extractor Module - Extracts flavor features from text descriptions
"""
import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from typing import List, Dict, Optional, Tuple
import re
from loguru import logger

class FlavorExtractor:
    """
    Extracts flavor features from item descriptions and flavor notes
    Creates embeddings for flavor similarity matching
    """
    
    # Flavor categories and their associated keywords
    FLAVOR_CATEGORIES = {
        'sweet': ['sweet', 'honey', 'caramel', 'sugar', 'maple', 'fruit', 'berry', 'mango', 'banana', 'date'],
        'savory': ['savory', 'umami', 'meaty', 'broth', 'stock', 'miso', 'soy', 'mushroom'],
        'spicy': ['spicy', 'chili', 'pepper', 'curry', 'masala', 'cayenne', 'sriracha', 'hot'],
        'tangy': ['tangy', 'sour', 'citrus', 'lemon', 'lime', 'vinegar', 'tamarind', 'pickle'],
        'creamy': ['creamy', 'cream', 'coconut', 'milk', 'yogurt', 'butter', 'rich', 'smooth'],
        'earthy': ['earthy', 'mushroom', 'beetroot', 'root', 'soil', 'forest', 'wood'],
        'floral': ['floral', 'rose', 'jasmine', 'lavender', 'saffron', 'chamomile', 'hibiscus'],
        'nutty': ['nutty', 'almond', 'walnut', 'peanut', 'sesame', 'hazelnut', 'pecan'],
        'herbal': ['herbal', 'mint', 'basil', 'cilantro', 'parsley', 'thyme', 'rosemary', 'oregano'],
        'smoky': ['smoky', 'smoke', 'roasted', 'grilled', 'charred', 'toasted', 'bbq'],
        'fresh': ['fresh', 'clean', 'light', 'refreshing', 'crisp', 'bright'],
        'comforting': ['comforting', 'hearty', 'warm', 'homestyle', 'traditional', 'classic']
    }
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize flavor extractor
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or self._default_config()
        self.vectorizer = None
        self.svd = None
        self.fitted = False
        
    def _default_config(self) -> Dict:
        """Default configuration"""
        return {
            'max_features': 100,
            'n_components': 20,
            'use_tfidf': True,
            'min_df': 2,
            'max_df': 0.95
        }
    
    def extract_from_text(self, texts: List[str], fit: bool = True) -> np.ndarray:
        """
        Extract flavor features from text descriptions
        
        Args:
            texts: List of text descriptions
            fit: Whether to fit the vectorizer
            
        Returns:
            Feature matrix
        """
        # Clean texts
        cleaned_texts = [self._clean_text(t) for t in texts]
        
        if fit:
            self.vectorizer = TfidfVectorizer(
                max_features=self.config['max_features'],
                min_df=self.config['min_df'],
                max_df=self.config['max_df'],
                ngram_range=(1, 2)
            )
            features = self.vectorizer.fit_transform(cleaned_texts).toarray()
            
            # Reduce dimensionality
            n_components = min(self.config['n_components'], features.shape[1])
            if n_components > 1:
                self.svd = TruncatedSVD(n_components=n_components, random_state=42)
                features = self.svd.fit_transform(features)
            
            self.fitted = True
        else:
            if self.vectorizer is None:
                raise ValueError("Vectorizer not fitted. Call fit first.")
            features = self.vectorizer.transform(cleaned_texts).toarray()
            if self.svd is not None:
                features = self.svd.transform(features)
        
        return features
    
    def extract_flavor_categories(self, flavor_notes: str) -> Dict[str, float]:
        """
        Extract flavor category scores from flavor notes
        
        Args:
            flavor_notes: String of flavor notes
            
        Returns:
            Dictionary of flavor category scores (0-1)
        """
        if pd.isna(flavor_notes):
            return {cat: 0.0 for cat in self.FLAVOR_CATEGORIES}
        
        text = flavor_notes.lower()
        scores = {}
        
        for category, keywords in self.FLAVOR_CATEGORIES.items():
            score = 0
            for keyword in keywords:
                if keyword in text:
                    score += 1
            scores[category] = min(1.0, score / 3)  # Normalize to 0-1
        
        return scores
    
    def get_dominant_flavor(self, flavor_scores: Dict[str, float]) -> str:
        """Get the dominant flavor category"""
        if not flavor_scores:
            return "balanced"
        return max(flavor_scores, key=flavor_scores.get)
    
    def calculate_flavor_similarity(self, flavor1: str, flavor2: str) -> float:
        """
        Calculate similarity between two flavor descriptions
        
        Args:
            flavor1: First flavor description
            flavor2: Second flavor description
            
        Returns:
            Similarity score (0-1)
        """
        scores1 = self.extract_flavor_categories(flavor1)
        scores2 = self.extract_flavor_categories(flavor2)
        
        # Calculate cosine similarity
        vec1 = np.array(list(scores1.values()))
        vec2 = np.array(list(scores2.values()))
        
        if np.linalg.norm(vec1) == 0 or np.linalg.norm(vec2) == 0:
            return 0.0
        
        return np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2))
    
    def _clean_text(self, text: str) -> str:
        """Clean text for vectorization"""
        if not isinstance(text, str):
            return ""
        
        # Lowercase
        text = text.lower()
        
        # Remove special characters
        text = re.sub(r'[^a-zA-Z\s]', ' ', text)
        
        # Remove extra spaces
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def create_flavor_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create flavor features for entire dataframe
        
        Args:
            df: DataFrame with 'flavor_notes' column
            
        Returns:
            DataFrame with flavor category columns
        """
        df_copy = df.copy()
        
        # Extract flavor scores for each row
        flavor_scores = df['flavor_notes'].apply(self.extract_flavor_categories)
        
        # Convert to columns
        for category in self.FLAVOR_CATEGORIES.keys():
            df_copy[f'flavor_{category}'] = flavor_scores.apply(lambda x: x.get(category, 0))
        
        # Add dominant flavor
        df_copy['dominant_flavor'] = flavor_scores.apply(self.get_dominant_flavor)
        
        return df_copy


if __name__ == "__main__":
    extractor = FlavorExtractor()
    
    test_flavors = [
        "sweet, fruity, mango, honey",
        "spicy, hot, chili, pepper",
        "creamy, coconut, rich, smooth"
    ]
    
    features = extractor.extract_from_text(test_flavors, fit=True)
    print(f"Extracted features shape: {features.shape}")