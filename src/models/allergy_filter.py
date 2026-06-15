"""
Allergy Filter Module - Filters items based on allergies
"""
import pandas as pd
import numpy as np
from typing import List, Dict, Optional, Set
from loguru import logger
import pickle

class AllergyFilter:
    """
    Filters and substitutes items based on allergy constraints
    """
    
    COMMON_ALLERGENS = ['dairy', 'nuts', 'gluten', 'soy', 'eggs', 'shellfish', 'sesame']
    
    SUBSTITUTE_MAP = {
        'dairy': 'oat milk, almond milk, coconut milk, soy milk',
        'nuts': 'sunflower seeds, pumpkin seeds, roasted chickpeas',
        'gluten': 'rice flour, almond flour, coconut flour, gluten-free flour',
        'soy': 'coconut aminos, liquid aminos, tamari',
        'eggs': 'flax egg (1 tbsp flax + 3 tbsp water), chia egg, mashed banana',
        'shellfish': 'mushrooms, jackfruit, hearts of palm',
        'sesame': 'poppy seeds, hemp seeds, flax seeds'
    }
    
    def __init__(self, df: pd.DataFrame = None):
        self.df = df
        self.allergen_columns = []
        
    def fit(self, df: pd.DataFrame):
        """Fit the filter on dataframe"""
        self.df = df.copy()
        self.allergen_columns = [f'contains_{a}' for a in self.COMMON_ALLERGENS if f'contains_{a}' in df.columns]
        logger.info(f"AllergyFilter fitted with {len(self.allergen_columns)} allergen columns")
    
    def filter_by_allergies(self, user_allergies: List[str]) -> pd.DataFrame:
        """Filter out items containing user's allergies"""
        if self.df is None:
            raise ValueError("Filter not fitted")
        
        filtered_df = self.df.copy()
        
        for allergy in user_allergies:
            col = f'contains_{allergy}'
            if col in filtered_df.columns:
                filtered_df = filtered_df[filtered_df[col] != 'Yes']
            else:
                logger.warning(f"Allergy column not found: {col}")
        
        logger.info(f"Filtered from {len(self.df)} to {len(filtered_df)} items")
        return filtered_df
    
    def get_allergy_status(self, item_id: str) -> Dict[str, bool]:
        """Get allergy status for an item"""
        if self.df is None:
            return {}
        
        item = self.df[self.df['item_id'] == item_id]
        if item.empty:
            return {}
        
        status = {}
        for allergy in self.COMMON_ALLERGENS:
            col = f'contains_{allergy}'
            if col in item.columns:
                status[allergy] = item.iloc[0][col] == 'Yes'
        
        return status
    
    def get_substitutes(self, item_id: str, allergy: str) -> List[str]:
        """Get substitute recommendations for an allergen in an item"""
        substitutes = []
        
        if allergy in self.SUBSTITUTE_MAP:
            substitutes = self.SUBSTITUTE_MAP[allergy].split(', ')
        
        # Find similar items without the allergen
        if self.df is not None:
            item = self.df[self.df['item_id'] == item_id]
            if not item.empty:
                similar_items = self.df[
                    (self.df['category'] == item.iloc[0]['category']) &
                    (self.df[f'contains_{allergy}'] != 'Yes')
                ].head(3)
                for _, row in similar_items.iterrows():
                    substitutes.append(f"Try: {row['item_name']}")
        
        return substitutes
    
    def save(self, path: str = "models/trained/allergy_filter.pkl"):
        """Save filter"""
        with open(path, 'wb') as f:
            pickle.dump({
                'allergen_columns': self.allergen_columns,
                'COMMON_ALLERGENS': self.COMMON_ALLERGENS,
                'SUBSTITUTE_MAP': self.SUBSTITUTE_MAP
            }, f)
    
    def load(self, path: str = "models/trained/allergy_filter.pkl"):
        """Load filter"""
        with open(path, 'rb') as f:
            data = pickle.load(f)
        self.allergen_columns = data['allergen_columns']