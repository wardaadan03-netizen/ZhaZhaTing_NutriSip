"""
Complete Feature Engineering Module
Creates features for ML models from raw data
"""
import pandas as pd
import numpy as np
from typing import List, Dict, Optional, Tuple
from sklearn.preprocessing import StandardScaler, MinMaxScaler, LabelEncoder
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from loguru import logger
import re

class FeatureEngineer:
    """
    Comprehensive feature engineering for NutriSip dataset
    Creates:
    - Numerical features (scaled)
    - Categorical features (encoded)
    - Text features (TF-IDF)
    - Interaction features
    - Health score features
    - Flavor profile features
    """
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize feature engineer
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or self._default_config()
        self.scalers = {}
        self.encoders = {}
        self.tfidf_vectorizer = None
        self.svd = None
        self.fitted = False
        
    def _default_config(self) -> Dict:
        """Default configuration"""
        return {
            'numerical_features': [
                'calories_per_serving', 'caffeine_mg', 'sugar_g_per_serving',
                'protein_g', 'preparation_time_minutes', 'price_pkr',
                'sweetness_level', 'spiciness_level', 'comfort_score'
            ],
            'categorical_features': [
                'category', 'subcategory', 'cuisine_origin', 'country',
                'difficulty_level', 'age_group_best'
            ],
            'allergy_features': [
                'contains_dairy', 'contains_nuts', 'contains_gluten',
                'contains_soy', 'contains_eggs'
            ],
            'text_features': ['item_name', 'flavor_notes', 'ingredients_list'],
            'target_features': ['health_score', 'is_healthy_choice'],
            'interaction_features': True,
            'n_components_svd': 50,
            'normalize': True
        }
    
    def create_features(self, df: pd.DataFrame, fit: bool = True) -> np.ndarray:
        """
        Create complete feature matrix
        
        Args:
            df: Input DataFrame
            fit: Whether to fit transformers (True for training, False for inference)
        
        Returns:
            Feature matrix as numpy array
        """
        logger.info("Creating feature matrix...")
        
        feature_list = []
        
        # 1. Numerical features
        num_features = self._create_numerical_features(df, fit=fit)
        if num_features is not None:
            feature_list.append(num_features)
            logger.info(f"Added numerical features: {num_features.shape[1]} dimensions")
        
        # 2. Categorical features
        cat_features = self._create_categorical_features(df, fit=fit)
        if cat_features is not None:
            feature_list.append(cat_features)
            logger.info(f"Added categorical features: {cat_features.shape[1]} dimensions")
        
        # 3. Allergy features
        allergy_features = self._create_allergy_features(df)
        if allergy_features is not None:
            feature_list.append(allergy_features)
            logger.info(f"Added allergy features: {allergy_features.shape[1]} dimensions")
        
        # 4. Text features (TF-IDF)
        text_features = self._create_text_features(df, fit=fit)
        if text_features is not None:
            feature_list.append(text_features)
            logger.info(f"Added text features: {text_features.shape[1]} dimensions")
        
        # 5. Interaction features
        if self.config['interaction_features']:
            interaction_features = self._create_interaction_features(df)
            if interaction_features is not None:
                feature_list.append(interaction_features)
                logger.info(f"Added interaction features: {interaction_features.shape[1]} dimensions")
        
        # Combine all features
        if not feature_list:
            logger.warning("No features created, returning random matrix")
            return np.random.rand(len(df), 10)
        
        feature_matrix = np.hstack(feature_list)
        
        # Reduce dimensionality with SVD if too large
        if feature_matrix.shape[1] > 200 and fit:
            feature_matrix = self._reduce_dimensions(feature_matrix, fit=fit)
            logger.info(f"Reduced dimensions to {feature_matrix.shape[1]}")
        
        # Handle NaN values
        feature_matrix = np.nan_to_num(feature_matrix, nan=0.0)
        
        self.fitted = True
        logger.info(f"Final feature matrix shape: {feature_matrix.shape}")
        
        return feature_matrix
    
    def _create_numerical_features(self, df: pd.DataFrame, fit: bool = True) -> Optional[np.ndarray]:
        """Create and scale numerical features"""
        num_cols = [col for col in self.config['numerical_features'] if col in df.columns]
        
        if not num_cols:
            return None
        
        # Extract numerical data
        num_data = df[num_cols].fillna(0).values
        
        # Handle infinite values
        num_data = np.nan_to_num(num_data, nan=0.0, posinf=0.0, neginf=0.0)
        
        # Scale features
        if fit:
            self.scalers['numerical'] = StandardScaler()
            num_data_scaled = self.scalers['numerical'].fit_transform(num_data)
        else:
            if 'numerical' in self.scalers:
                num_data_scaled = self.scalers['numerical'].transform(num_data)
            else:
                num_data_scaled = num_data
        
        return num_data_scaled
    
    def _create_categorical_features(self, df: pd.DataFrame, fit: bool = True) -> Optional[np.ndarray]:
        """Create one-hot encoded categorical features"""
        cat_cols = [col for col in self.config['categorical_features'] if col in df.columns]
        
        if not cat_cols:
            return None
        
        # Fill missing with 'Unknown'
        df_cat = df[cat_cols].fillna('Unknown')
        
        # One-hot encode
        if fit:
            # Get all unique categories
            all_categories = {}
            for col in cat_cols:
                all_categories[col] = sorted(df_cat[col].unique())
            
            # Create encoding
            encoded_list = []
            for col in cat_cols:
                for category in all_categories[col]:
                    encoded_list.append((df_cat[col] == category).astype(int).values)
            
            cat_encoded = np.column_stack(encoded_list)
            self.categorical_mapping = all_categories
            
        else:
            # Use saved mapping
            if not hasattr(self, 'categorical_mapping'):
                return None
            
            encoded_list = []
            for col in cat_cols:
                for category in self.categorical_mapping.get(col, []):
                    encoded_list.append((df_cat[col] == category).astype(int).values)
            
            cat_encoded = np.column_stack(encoded_list) if encoded_list else np.zeros((len(df), 0))
        
        return cat_encoded
    
    def _create_allergy_features(self, df: pd.DataFrame) -> Optional[np.ndarray]:
        """Create binary allergy features"""
        allergy_cols = [col for col in self.config['allergy_features'] if col in df.columns]
        
        if not allergy_cols:
            return None
        
        # Convert 'Yes'/'No' to 1/0
        allergy_data = df[allergy_cols].fillna('No')
        
        allergy_encoded = (allergy_data == 'Yes').astype(int).values
        
        return allergy_encoded
    
    def _create_text_features(self, df: pd.DataFrame, fit: bool = True) -> Optional[np.ndarray]:
        """Create TF-IDF features from text columns"""
        text_cols = [col for col in self.config['text_features'] if col in df.columns]
        
        if not text_cols:
            return None
        
        # Combine text columns
        combined_text = df[text_cols].fillna('').apply(
            lambda row: ' '.join(row.values.astype(str)), axis=1
        ).values
        
        # Clean text
        combined_text = [self._clean_text(t) for t in combined_text]
        
        if fit:
            self.tfidf_vectorizer = TfidfVectorizer(
                max_features=100,
                stop_words='english',
                ngram_range=(1, 2)
            )
            text_features = self.tfidf_vectorizer.fit_transform(combined_text).toarray()
        else:
            if self.tfidf_vectorizer is None:
                return None
            text_features = self.tfidf_vectorizer.transform(combined_text).toarray()
        
        return text_features
    
    def _create_interaction_features(self, df: pd.DataFrame) -> Optional[np.ndarray]:
        """Create interaction features between numerical columns"""
        num_cols = [col for col in self.config['numerical_features'] if col in df.columns]
        
        if len(num_cols) < 2:
            return None
        
        # Create pairwise ratios and products
        interaction_list = []
        
        for i in range(len(num_cols)):
            for j in range(i+1, len(num_cols)):
                col1 = num_cols[i]
                col2 = num_cols[j]
                
                # Ratio (avoid division by zero)
                ratio = df[col1] / (df[col2] + 1e-6)
                interaction_list.append(ratio.fillna(0).values.reshape(-1, 1))
                
                # Product
                product = df[col1] * df[col2]
                interaction_list.append(product.fillna(0).values.reshape(-1, 1))
        
        if not interaction_list:
            return None
        
        return np.hstack(interaction_list)
    
    def _reduce_dimensions(self, features: np.ndarray, fit: bool = True, 
                          n_components: int = None) -> np.ndarray:
        """Reduce dimensionality using Truncated SVD"""
        if n_components is None:
            n_components = min(self.config['n_components_svd'], features.shape[1] - 1, features.shape[0] - 1)
        
        if n_components <= 0 or n_components >= features.shape[1]:
            return features
        
        if fit:
            self.svd = TruncatedSVD(n_components=n_components, random_state=42)
            features_reduced = self.svd.fit_transform(features)
        else:
            if self.svd is None:
                return features
            features_reduced = self.svd.transform(features)
        
        return features_reduced
    
    def _clean_text(self, text: str) -> str:
        """Clean text for TF-IDF"""
        if not isinstance(text, str):
            return ""
        
        # Lowercase
        text = text.lower()
        
        # Remove special characters
        text = re.sub(r'[^a-zA-Z\s]', ' ', text)
        
        # Remove extra spaces
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def create_user_features(self, user_preferences: Dict) -> np.ndarray:
        """
        Create feature vector from user preferences
        
        Args:
            user_preferences: Dictionary of user preferences
            
        Returns:
            User feature vector
        """
        if not self.fitted:
            logger.warning("Feature engineer not fitted yet")
            return np.zeros(100)
        
        features = []
        
        # Numerical preferences
        num_prefs = [
            user_preferences.get('max_calories', 500),
            user_preferences.get('max_caffeine', 100),
            user_preferences.get('max_sugar', 20),
            user_preferences.get('max_price', 1000),
            user_preferences.get('preferred_sweetness', 5),
            user_preferences.get('preferred_spiciness', 5)
        ]
        
        # Scale if scaler exists
        if 'numerical' in self.scalers:
            num_scaled = self.scalers['numerical'].transform([num_prefs])[0]
            features.extend(num_scaled)
        else:
            features.extend(num_prefs)
        
        # Categorical preferences (one-hot)
        cat_prefs = [
            user_preferences.get('preferred_category', ''),
            user_preferences.get('preferred_cuisine', ''),
            user_preferences.get('difficulty', 'Medium')
        ]
        
        if hasattr(self, 'categorical_mapping'):
            for i, (col, mapping) in enumerate(self.categorical_mapping.items()):
                if i < len(cat_prefs):
                    pref_value = cat_prefs[i]
                    for category in mapping:
                        features.append(1 if pref_value == category else 0)
        
        # Add zeros to reach expected dimension
        expected_dim = 100
        if len(features) < expected_dim:
            features.extend([0] * (expected_dim - len(features)))
        elif len(features) > expected_dim:
            features = features[:expected_dim]
        
        return np.array(features).reshape(1, -1)
    
    def get_feature_names(self) -> List[str]:
        """Get names of all features"""
        feature_names = []
        
        # Numerical feature names
        for col in self.config['numerical_features']:
            feature_names.append(f"num_{col}")
        
        # Categorical feature names
        if hasattr(self, 'categorical_mapping'):
            for col, categories in self.categorical_mapping.items():
                for cat in categories:
                    feature_names.append(f"cat_{col}_{cat}")
        
        # Allergy feature names
        for col in self.config['allergy_features']:
            feature_names.append(f"allergy_{col}")
        
        # Text feature names
        if self.tfidf_vectorizer is not None:
            for i, term in enumerate(self.tfidf_vectorizer.get_feature_names_out()):
                feature_names.append(f"text_{term}")
        
        return feature_names[:500]  # Limit to 500
    
    def save(self, path: str = "models/trained/feature_engineer.pkl"):
        """Save feature engineer to disk"""
        import pickle
        with open(path, 'wb') as f:
            pickle.dump({
                'config': self.config,
                'scalers': self.scalers,
                'encoders': self.encoders,
                'tfidf_vectorizer': self.tfidf_vectorizer,
                'svd': self.svd,
                'categorical_mapping': getattr(self, 'categorical_mapping', {}),
                'fitted': self.fitted
            }, f)
        logger.info(f"Feature engineer saved to {path}")
    
    def load(self, path: str = "models/trained/feature_engineer.pkl"):
        """Load feature engineer from disk"""
        import pickle
        with open(path, 'rb') as f:
            data = pickle.load(f)
        
        self.config = data['config']
        self.scalers = data['scalers']
        self.encoders = data['encoders']
        self.tfidf_vectorizer = data['tfidf_vectorizer']
        self.svd = data['svd']
        self.categorical_mapping = data['categorical_mapping']
        self.fitted = data['fitted']
        
        logger.info(f"Feature engineer loaded from {path}")


# Quick function for feature extraction
def quick_features(df: pd.DataFrame) -> np.ndarray:
    """Quick feature extraction for prototyping"""
    engineer = FeatureEngineer()
    return engineer.create_features(df, fit=True)


if __name__ == "__main__":
    # Test feature engineer
    from src.data.loader import DataLoader
    
    loader = DataLoader()
    df = loader.load_dataset(sample_size=1000)
    
    engineer = FeatureEngineer()
    features = engineer.create_features(df, fit=True)
    
    print(f"Features shape: {features.shape}")
    print(f"Feature names sample: {engineer.get_feature_names()[:10]}")