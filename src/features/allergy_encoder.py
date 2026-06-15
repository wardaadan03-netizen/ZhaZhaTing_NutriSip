"""
Allergy Encoder Module - Encodes allergy information for filtering and recommendations
"""
import pandas as pd
import numpy as np
from typing import List, Dict, Optional, Set, Tuple
from collections import defaultdict
from loguru import logger

class AllergyEncoder:
    """
    Encodes allergy information and provides filtering capabilities
    """
    
    # Standard allergen list
    COMMON_ALLERGENS = [
        'dairy', 'milk', 'cheese', 'yogurt', 'butter', 'cream',
        'nuts', 'almonds', 'walnuts', 'cashews', 'peanuts', 'tree nuts',
        'gluten', 'wheat', 'barley', 'rye', 'oats',
        'soy', 'tofu', 'edamame', 'soy sauce',
        'eggs', 'egg whites', 'egg yolk',
        'shellfish', 'shrimp', 'crab', 'lobster', 'prawn',
        'fish', 'salmon', 'tuna', 'cod',
        'sesame', 'sesame seeds', 'tahini',
        'sulfites', 'preservatives',
        'corn', 'maize',
        'mustard', 'mustard seeds'
    ]
    
    # Mapping from common names to standard allergen names
    ALLERGEN_MAPPING = {
        'milk': 'dairy',
        'cheese': 'dairy',
        'butter': 'dairy',
        'cream': 'dairy',
        'yogurt': 'dairy',
        'wheat': 'gluten',
        'barley': 'gluten',
        'rye': 'gluten',
        'peanut': 'nuts',
        'peanuts': 'nuts',
        'tree nut': 'nuts',
        'tree nuts': 'nuts',
        'soy sauce': 'soy',
        'tofu': 'soy',
        'egg': 'eggs',
        'shrimp': 'shellfish',
        'crab': 'shellfish'
    }
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize allergy encoder
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or self._default_config()
        self.allergen_columns = []
        
    def _default_config(self) -> Dict:
        """Default configuration"""
        return {
            'binary_encoding': True,
            'include_severity': False,
            'default_substitutes': {
                'dairy': 'oat milk, almond milk, coconut milk',
                'nuts': 'sunflower seeds, pumpkin seeds, roasted chickpeas',
                'gluten': 'rice flour, almond flour, coconut flour',
                'soy': 'coconut aminos, liquid aminos',
                'eggs': 'flax egg (1 tbsp flax + 3 tbsp water), chia egg',
                'shellfish': 'mushrooms, jackfruit',
                'sesame': 'poppy seeds, hemp seeds'
            }
        }
    
    def encode_allergens(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Create binary columns for each allergen
        
        Args:
            df: DataFrame with ingredient information
            
        Returns:
            DataFrame with allergen columns added
        """
        df_copy = df.copy()
        
        # Check for existing allergen columns
        existing_allergy_cols = [col for col in df.columns if col.startswith('contains_')]
        
        if existing_allergy_cols:
            # Use existing columns
            for col in existing_allergy_cols:
                allergen = col.replace('contains_', '')
                self.allergen_columns.append(allergen)
                df_copy[col] = df_copy[col].apply(lambda x: 1 if str(x).lower() == 'yes' else 0)
        else:
            # Create from ingredients text
            for allergen in self.COMMON_ALLERGENS[:10]:  # Top 10 allergens
                col_name = f'contains_{allergen}'
                self.allergen_columns.append(allergen)
                
                if 'ingredients_list' in df.columns:
                    df_copy[col_name] = df_copy['ingredients_list'].apply(
                        lambda x: self._contains_allergen(str(x), allergen)
                    )
                else:
                    df_copy[col_name] = 0
        
        return df_copy
    
    def _contains_allergen(self, ingredients: str, allergen: str) -> int:
        """Check if ingredients contain an allergen"""
        if not ingredients:
            return 0
        
        ingredients_lower = ingredients.lower()
        allergen_lower = allergen.lower()
        
        # Direct match
        if allergen_lower in ingredients_lower:
            return 1
        
        # Check mapping
        for key, value in self.ALLERGEN_MAPPING.items():
            if value == allergen_lower and key in ingredients_lower:
                return 1
        
        return 0
    
    def filter_by_allergies(self, df: pd.DataFrame, user_allergies: List[str]) -> pd.DataFrame:
        """
        Filter items based on user allergies
        
        Args:
            df: DataFrame with allergen columns
            user_allergies: List of user's allergies
            
        Returns:
            Filtered DataFrame with safe items
        """
        filtered_df = df.copy()
        
        for allergy in user_allergies:
            allergy_norm = allergy.lower().strip()
            
            # Try exact column match
            col_name = f'contains_{allergy_norm}'
            if col_name in filtered_df.columns:
                filtered_df = filtered_df[filtered_df[col_name] == 0]
            else:
                # Try partial match
                matching_cols = [col for col in filtered_df.columns if allergy_norm in col.lower()]
                for col in matching_cols:
                    filtered_df = filtered_df[filtered_df[col] == 0]
        
        logger.info(f"Filtered {len(df) - len(filtered_df)} items due to allergies")
        return filtered_df
    
    def get_allergy_summary(self, df: pd.DataFrame) -> Dict:
        """
        Get summary of allergen distribution
        
        Args:
            df: DataFrame with allergen columns
            
        Returns:
            Dictionary with allergen statistics
        """
        summary = {}
        
        for col in self.allergen_columns:
            col_name = f'contains_{col}'
            if col_name in df.columns:
                count = df[col_name].sum()
                percentage = (count / len(df)) * 100
                summary[col] = {
                    'count': int(count),
                    'percentage': round(percentage, 2)
                }
        
        return summary
    
    def get_substitute_recommendations(self, item: pd.Series, allergies: List[str]) -> Dict[str, str]:
        """
        Get substitute recommendations for allergens in an item
        
        Args:
            item: Item Series
            allergies: List of user's allergies
            
        Returns:
            Dictionary mapping allergen to substitute recommendation
        """
        substitutes = {}
        
        for allergy in allergies:
            col_name = f'contains_{allergy}'
            if col_name in item and item[col_name] == 1:
                if allergy in self.config['default_substitutes']:
                    substitutes[allergy] = self.config['default_substitutes'][allergy]
                else:
                    substitutes[allergy] = f"Choose {allergy}-free alternative"
        
        return substitutes
    
    def get_allergy_safe_items(self, df: pd.DataFrame, allergies: List[str], top_k: int = 10) -> pd.DataFrame:
        """
        Get top allergy-safe items
        
        Args:
            df: DataFrame with allergen columns
            allergies: List of allergies to avoid
            top_k: Number of items to return
            
        Returns:
            DataFrame with safe items, sorted by health score
        """
        safe_df = self.filter_by_allergies(df, allergies)
        
        if 'health_score' in safe_df.columns:
            safe_df = safe_df.sort_values('health_score', ascending=False)
        
        return safe_df.head(top_k)
    
    def get_allergen_free_percentage(self, df: pd.DataFrame, allergen: str) -> float:
        """Get percentage of items free from a specific allergen"""
        col_name = f'contains_{allergen}'
        if col_name not in df.columns:
            return 100.0
        
        free_count = (df[col_name] == 0).sum()
        return (free_count / len(df)) * 100


if __name__ == "__main__":
    from src.data.loader import DataLoader
    
    loader = DataLoader()
    df = loader.load_dataset(sample_size=500)
    
    encoder = AllergyEncoder()
    df_encoded = encoder.encode_allergens(df)
    
    print(f"Allergen columns: {encoder.allergen_columns}")
    
    safe_df = encoder.filter_by_allergies(df_encoded, ['dairy', 'nuts'])
    print(f"Safe items: {len(safe_df)}")