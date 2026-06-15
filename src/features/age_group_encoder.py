"""
Age Group Encoder Module - Encodes age-appropriateness for items
"""
import pandas as pd
import numpy as np
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass
from loguru import logger

@dataclass
class AgeSuitability:
    """Age suitability information"""
    infants_0_1: bool = False
    toddlers_1_3: bool = False
    children_4_8: bool = False
    preteens_9_12: bool = False
    teens_13_17: bool = False
    young_adults_18_25: bool = True
    adults_26_40: bool = True
    middle_age_41_60: bool = True
    seniors_60_plus: bool = True

class AgeGroupEncoder:
    """
    Encodes age group information and provides age-based filtering
    """
    
    AGE_GROUPS = {
        'infant': (0, 1),
        'toddler': (1, 3),
        'child': (4, 8),
        'preteen': (9, 12),
        'teen': (13, 17),
        'young_adult': (18, 25),
        'adult': (26, 40),
        'middle_age': (41, 60),
        'senior': (60, 120)
    }
    
    # Limits for different age groups
    AGE_LIMITS = {
        'infant': {'caffeine_mg': 0, 'sugar_g': 0, 'calories': 50},
        'toddler': {'caffeine_mg': 0, 'sugar_g': 10, 'calories': 150},
        'child': {'caffeine_mg': 50, 'sugar_g': 15, 'calories': 250},
        'preteen': {'caffeine_mg': 100, 'sugar_g': 20, 'calories': 350},
        'teen': {'caffeine_mg': 150, 'sugar_g': 25, 'calories': 450},
        'young_adult': {'caffeine_mg': 300, 'sugar_g': 35, 'calories': 600},
        'adult': {'caffeine_mg': 400, 'sugar_g': 35, 'calories': 700},
        'middle_age': {'caffeine_mg': 400, 'sugar_g': 30, 'calories': 600},
        'senior': {'caffeine_mg': 300, 'sugar_g': 25, 'calories': 500}
    }
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize age group encoder
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or self._default_config()
        
    def _default_config(self) -> Dict:
        """Default configuration"""
        return {
            'use_limits': True,
            'default_suitable': True,
            'age_column': 'age_group_best'
        }
    
    def encode_age_suitability(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Encode age suitability for each item
        
        Args:
            df: DataFrame with nutritional information
            
        Returns:
            DataFrame with age suitability columns
        """
        df_copy = df.copy()
        
        # Create age suitability columns
        for age_group in self.AGE_GROUPS.keys():
            col_name = f'suitable_for_{age_group}'
            df_copy[col_name] = df_copy.apply(
                lambda row: self._is_suitable_for_age(row, age_group),
                axis=1
            )
        
        return df_copy
    
    def _is_suitable_for_age(self, row: pd.Series, age_group: str) -> bool:
        """
        Determine if an item is suitable for a specific age group
        
        Args:
            row: Item row
            age_group: Age group to check
            
        Returns:
            True if suitable, False otherwise
        """
        if not self.config['use_limits']:
            return True
        
        limits = self.AGE_LIMITS.get(age_group, {})
        
        # Check caffeine
        if 'caffeine_mg' in row and pd.notna(row['caffeine_mg']):
            if row['caffeine_mg'] > limits.get('caffeine_mg', 999):
                return False
        
        # Check sugar
        if 'sugar_g_per_serving' in row and pd.notna(row['sugar_g_per_serving']):
            if row['sugar_g_per_serving'] > limits.get('sugar_g', 999):
                return False
        
        # Check calories
        if 'calories_per_serving' in row and pd.notna(row['calories_per_serving']):
            if row['calories_per_serving'] > limits.get('calories', 999):
                return False
        
        # Check alcohol (assuming non-alcoholic for this dataset)
        if 'is_alcoholic' in row and row.get('is_alcoholic') == 'Yes':
            if age_group in ['infant', 'toddler', 'child', 'preteen', 'teen']:
                return False
        
        return True
    
    def filter_by_age(self, df: pd.DataFrame, age_group: str) -> pd.DataFrame:
        """
        Filter items suitable for a specific age group
        
        Args:
            df: DataFrame with age suitability columns
            age_group: Age group to filter for
            
        Returns:
            Filtered DataFrame
        """
        col_name = f'suitable_for_{age_group}'
        
        if col_name in df.columns:
            filtered_df = df[df[col_name] == True]
        else:
            # Fallback: filter based on limits
            filtered_df = df[df.apply(lambda row: self._is_suitable_for_age(row, age_group), axis=1)]
        
        logger.info(f"Filtered to {len(filtered_df)} items suitable for {age_group}")
        return filtered_df
    
    def get_best_age_group(self, row: pd.Series) -> str:
        """
        Determine the best age group for an item
        
        Args:
            row: Item row
            
        Returns:
            Best age group as string
        """
        for age_group in self.AGE_GROUPS.keys():
            if self._is_suitable_for_age(row, age_group):
                return age_group
        return 'adult'
    
    def get_age_recommendations(self, df: pd.DataFrame, age_group: str, top_k: int = 10) -> pd.DataFrame:
        """
        Get top recommendations for a specific age group
        
        Args:
            df: DataFrame with items
            age_group: Target age group
            top_k: Number of recommendations
            
        Returns:
            DataFrame with suitable items, sorted by health score
        """
        suitable_df = self.filter_by_age(df, age_group)
        
        if 'health_score' in suitable_df.columns:
            suitable_df = suitable_df.sort_values('health_score', ascending=False)
        
        return suitable_df.head(top_k)
    
    def get_age_group_distribution(self, df: pd.DataFrame) -> Dict:
        """
        Get distribution of items across age groups
        
        Args:
            df: DataFrame with age suitability columns
            
        Returns:
            Dictionary with counts per age group
        """
        distribution = {}
        
        for age_group in self.AGE_GROUPS.keys():
            col_name = f'suitable_for_{age_group}'
            if col_name in df.columns:
                count = df[col_name].sum()
                distribution[age_group] = int(count)
            else:
                distribution[age_group] = 0
        
        return distribution
    
    def create_age_feature_vector(self, df: pd.DataFrame) -> np.ndarray:
        """
        Create feature vector from age suitability
        
        Args:
            df: DataFrame with age suitability columns
            
        Returns:
            Feature matrix
        """
        age_cols = [f'suitable_for_{age}' for age in self.AGE_GROUPS.keys()]
        available_cols = [col for col in age_cols if col in df.columns]
        
        if available_cols:
            return df[available_cols].astype(int).values
        else:
            return np.zeros((len(df), len(self.AGE_GROUPS)))


if __name__ == "__main__":
    from src.data.loader import DataLoader
    
    loader = DataLoader()
    df = loader.load_dataset(sample_size=500)
    
    encoder = AgeGroupEncoder()
    df_encoded = encoder.encode_age_suitability(df)
    
    child_df = encoder.filter_by_age(df_encoded, 'child')
    print(f"Child-suitable items: {len(child_df)}")
    
    print(f"Age group distribution: {encoder.get_age_group_distribution(df_encoded)}")