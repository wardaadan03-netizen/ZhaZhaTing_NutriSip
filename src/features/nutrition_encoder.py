"""
Nutrition Encoder Module - Encodes nutritional information into feature vectors
"""
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, MinMaxScaler
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from loguru import logger

@dataclass
class NutritionProfile:
    """Nutritional profile of an item"""
    calories: float
    protein: float
    carbs: float
    fat: float
    sugar: float
    fiber: float
    sodium: float
    caffeine: float

class NutritionEncoder:
    """
    Encodes nutritional information into standardized feature vectors
    Handles missing values and normalization
    """
    
    # Reference values for normalization (based on per serving)
    NUTRITION_RANGES = {
        'calories': (50, 500),      # min, max
        'protein_g': (0, 30),
        'carbs_g': (0, 80),
        'fat_g': (0, 30),
        'sugar_g': (0, 40),
        'fiber_g': (0, 15),
        'sodium_mg': (0, 1000),
        'caffeine_mg': (0, 150)
    }
    
    # Nutrient weights for health score calculation
    NUTRIENT_WEIGHTS = {
        'calories': -0.3,
        'protein': 0.4,
        'carbs': -0.1,
        'fat': -0.2,
        'sugar': -0.5,
        'fiber': 0.3,
        'sodium': -0.2,
        'caffeine': -0.1
    }
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize nutrition encoder
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or self._default_config()
        self.scaler = None
        self.fitted = False
        
    def _default_config(self) -> Dict:
        """Default configuration"""
        return {
            'normalize': True,
            'handle_missing': 'mean',  # 'mean', 'median', 'zero'
            'clip_outliers': True,
            'scaler_type': 'minmax'  # 'minmax', 'standard'
        }
    
    def fit(self, df: pd.DataFrame):
        """Fit the encoder on training data"""
        nutrition_cols = self._get_nutrition_columns(df)
        nutrition_data = df[nutrition_cols].fillna(0)
        
        if self.config['normalize']:
            if self.config['scaler_type'] == 'minmax':
                self.scaler = MinMaxScaler()
            else:
                self.scaler = StandardScaler()
            self.scaler.fit(nutrition_data)
        
        self.fitted = True
        logger.info(f"Nutrition encoder fitted on {len(nutrition_cols)} columns")
    
    def transform(self, df: pd.DataFrame) -> np.ndarray:
        """
        Transform nutritional data into feature vectors
        
        Args:
            df: DataFrame with nutrition columns
            
        Returns:
            Feature matrix
        """
        nutrition_cols = self._get_nutrition_columns(df)
        nutrition_data = df[nutrition_cols].fillna(0).values
        
        if self.config['clip_outliers']:
            nutrition_data = self._clip_outliers(nutrition_data, nutrition_cols)
        
        if self.config['normalize'] and self.scaler is not None:
            nutrition_data = self.scaler.transform(nutrition_data)
        
        return nutrition_data
    
    def fit_transform(self, df: pd.DataFrame) -> np.ndarray:
        """Fit and transform in one step"""
        self.fit(df)
        return self.transform(df)
    
    def calculate_nutrition_score(self, row: pd.Series) -> float:
        """
        Calculate a health score based on nutritional content
        
        Args:
            row: DataFrame row with nutrition columns
            
        Returns:
            Health score (0-100)
        """
        score = 50  # Start at neutral
        
        for nutrient, weight in self.NUTRIENT_WEIGHTS.items():
            col_name = self._get_column_name(nutrient)
            if col_name in row and pd.notna(row[col_name]):
                value = float(row[col_name])
                
                # Normalize value to 0-1 range
                min_val, max_val = self.NUTRITION_RANGES.get(nutrient, (0, 100))
                normalized = max(0, min(1, (value - min_val) / (max_val - min_val)))
                
                # Apply weight
                score += weight * normalized * 20  # Scale impact
        
        return max(0, min(100, score))
    
    def _get_nutrition_columns(self, df: pd.DataFrame) -> List[str]:
        """Get available nutrition columns"""
        possible_cols = [
            'calories_per_serving', 'protein_g', 'carbohydrates_g',
            'fat_g', 'sugar_g_per_serving', 'fiber_g',
            'sodium_mg', 'caffeine_mg'
        ]
        return [col for col in possible_cols if col in df.columns]
    
    def _get_column_name(self, nutrient: str) -> str:
        """Map nutrient name to column name"""
        mapping = {
            'calories': 'calories_per_serving',
            'protein': 'protein_g',
            'carbs': 'carbohydrates_g',
            'fat': 'fat_g',
            'sugar': 'sugar_g_per_serving',
            'fiber': 'fiber_g',
            'sodium': 'sodium_mg',
            'caffeine': 'caffeine_mg'
        }
        return mapping.get(nutrient, nutrient)
    
    def _clip_outliers(self, data: np.ndarray, cols: List[str]) -> np.ndarray:
        """Clip outliers to reasonable ranges"""
        for i, col in enumerate(cols):
            nutrient = col.split('_')[0] if '_' in col else col
            if nutrient in self.NUTRITION_RANGES:
                min_val, max_val = self.NUTRITION_RANGES[nutrient]
                data[:, i] = np.clip(data[:, i], min_val, max_val)
        return data
    
    def create_nutrition_profile(self, row: pd.Series) -> NutritionProfile:
        """Create a NutritionProfile object from a row"""
        return NutritionProfile(
            calories=float(row.get('calories_per_serving', 0)),
            protein=float(row.get('protein_g', 0)),
            carbs=float(row.get('carbohydrates_g', 0)),
            fat=float(row.get('fat_g', 0)),
            sugar=float(row.get('sugar_g_per_serving', 0)),
            fiber=float(row.get('fiber_g', 0)),
            sodium=float(row.get('sodium_mg', 0)),
            caffeine=float(row.get('caffeine_mg', 0))
        )
    
    def compare_nutrition(self, profile1: NutritionProfile, profile2: NutritionProfile) -> Dict:
        """Compare two nutrition profiles"""
        diff = {
            'calories': profile1.calories - profile2.calories,
            'protein': profile1.protein - profile2.protein,
            'sugar': profile1.sugar - profile2.sugar,
            'caffeine': profile1.caffeine - profile2.caffeine
        }
        
        better = 'first' if profile1.calories < profile2.calories and profile1.sugar < profile2.sugar else 'second'
        
        return {'difference': diff, 'healthier': better}
    
    def get_nutrition_summary(self, df: pd.DataFrame) -> Dict:
        """Get summary statistics of nutrition data"""
        nutrition_cols = self._get_nutrition_columns(df)
        summary = {}
        
        for col in nutrition_cols:
            summary[col] = {
                'mean': df[col].mean(),
                'median': df[col].median(),
                'min': df[col].min(),
                'max': df[col].max(),
                'std': df[col].std()
            }
        
        return summary


if __name__ == "__main__":
    from src.data.loader import DataLoader
    
    loader = DataLoader()
    df = loader.load_dataset(sample_size=100)
    
    encoder = NutritionEncoder()
    features = encoder.fit_transform(df)
    
    print(f"Nutrition features shape: {features.shape}")
    print(f"Sample nutrition score: {encoder.calculate_nutrition_score(df.iloc[0])}")