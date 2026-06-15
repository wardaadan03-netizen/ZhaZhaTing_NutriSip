"""
Data Preprocessor Module - Prepares data for ML models
"""
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, MinMaxScaler, LabelEncoder
from sklearn.impute import SimpleImputer
from typing import List, Optional, Dict, Tuple
from loguru import logger
import pickle
from pathlib import Path

class DataPreprocessor:
    """
    Comprehensive data preprocessing for ML models
    Handles scaling, encoding, and feature transformation
    """
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize preprocessor
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or self._default_config()
        self.scalers = {}
        self.encoders = {}
        self.imputers = {}
        self.fitted = False
        
    def _default_config(self) -> Dict:
        """Default configuration"""
        return {
            'numerical_scaler': 'standard',  # 'standard', 'minmax', 'robust'
            'categorical_encoding': 'label',  # 'label', 'onehot', 'target'
            'handle_missing': True,
            'normalize_target': False,
            'remove_outliers': False
        }
    
    def fit(self, df: pd.DataFrame, target_col: Optional[str] = None):
        """
        Fit preprocessor on training data
        
        Args:
            df: Input DataFrame
            target_col: Target column name (optional)
        """
        logger.info("Fitting preprocessor...")
        
        # Identify column types
        self.numerical_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        self.categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
        
        if target_col and target_col in self.numerical_cols:
            self.numerical_cols.remove(target_col)
        if target_col and target_col in self.categorical_cols:
            self.categorical_cols.remove(target_col)
        
        # Fit numerical scalers
        if self.numerical_cols:
            if self.config['numerical_scaler'] == 'standard':
                self.scalers['numerical'] = StandardScaler()
            elif self.config['numerical_scaler'] == 'minmax':
                self.scalers['numerical'] = MinMaxScaler()
            else:
                self.scalers['numerical'] = StandardScaler()
            
            self.scalers['numerical'].fit(df[self.numerical_cols].fillna(0))
            
            # Fit imputers
            if self.config['handle_missing']:
                self.imputers['numerical'] = SimpleImputer(strategy='median')
                self.imputers['numerical'].fit(df[self.numerical_cols])
        
        # Fit categorical encoders
        if self.categorical_cols:
            for col in self.categorical_cols:
                self.encoders[col] = LabelEncoder()
                # Handle unseen categories
                unique_vals = df[col].fillna('unknown').unique()
                self.encoders[col].fit(unique_vals)
        
        self.fitted = True
        logger.info(f"Preprocessor fitted. Numerical: {len(self.numerical_cols)}, Categorical: {len(self.categorical_cols)}")
    
    def transform(self, df: pd.DataFrame) -> np.ndarray:
        """
        Transform data using fitted preprocessor
        
        Args:
            df: Input DataFrame
            
        Returns:
            Transformed feature matrix
        """
        if not self.fitted:
            raise ValueError("Preprocessor not fitted. Call fit() first.")
        
        features = []
        
        # Transform numerical features
        if self.numerical_cols:
            num_data = df[self.numerical_cols].copy()
            
            if self.config['handle_missing']:
                num_data = self.imputers['numerical'].transform(num_data)
            else:
                num_data = num_data.fillna(0).values
            
            num_data = self.scalers['numerical'].transform(num_data)
            features.append(num_data)
        
        # Transform categorical features
        if self.categorical_cols:
            for col in self.categorical_cols:
                if col in df.columns:
                    col_data = df[col].fillna('unknown').astype(str)
                    # Handle unseen labels
                    col_data = col_data.apply(
                        lambda x: x if x in self.encoders[col].classes_ else 'unknown'
                    )
                    encoded = self.encoders[col].transform(col_data)
                    features.append(encoded.reshape(-1, 1))
        
        if not features:
            logger.warning("No features to transform")
            return np.zeros((len(df), 1))
        
        return np.hstack(features)
    
    def fit_transform(self, df: pd.DataFrame, target_col: Optional[str] = None) -> np.ndarray:
        """Fit and transform in one step"""
        self.fit(df, target_col)
        return self.transform(df)
    
    def inverse_transform_numerical(self, data: np.ndarray, cols: List[str]) -> pd.DataFrame:
        """Inverse transform numerical features back to original scale"""
        if 'numerical' not in self.scalers:
            raise ValueError("Numerical scaler not fitted")
        
        inv_data = self.scalers['numerical'].inverse_transform(data)
        return pd.DataFrame(inv_data, columns=cols)
    
    def save(self, path: str = "models/trained/preprocessor.pkl"):
        """Save preprocessor to disk"""
        with open(path, 'wb') as f:
            pickle.dump({
                'config': self.config,
                'scalers': self.scalers,
                'encoders': self.encoders,
                'imputers': self.imputers,
                'numerical_cols': self.numerical_cols,
                'categorical_cols': self.categorical_cols,
                'fitted': self.fitted
            }, f)
        logger.info(f"Preprocessor saved to {path}")
    
    def load(self, path: str = "models/trained/preprocessor.pkl"):
        """Load preprocessor from disk"""
        with open(path, 'rb') as f:
            data = pickle.load(f)
        
        self.config = data['config']
        self.scalers = data['scalers']
        self.encoders = data['encoders']
        self.imputers = data['imputers']
        self.numerical_cols = data['numerical_cols']
        self.categorical_cols = data['categorical_cols']
        self.fitted = data['fitted']
        
        logger.info(f"Preprocessor loaded from {path}")


if __name__ == "__main__":
    # Test preprocessor
    from src.data.loader import DataLoader
    
    loader = DataLoader()
    df = loader.load_dataset(sample_size=1000)
    
    preprocessor = DataPreprocessor()
    features = preprocessor.fit_transform(df)
    
    print(f"Features shape: {features.shape}")