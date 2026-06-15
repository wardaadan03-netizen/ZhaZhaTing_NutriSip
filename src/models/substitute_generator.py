"""
Substitute Generator - Creates ingredient substitutions for allergies
"""
import pandas as pd
import re
from typing import List, Dict, Optional, Tuple
from loguru import logger
import json

class SubstituteGenerator:
    """
    Generates ingredient substitutions for common allergens
    """
    
    SUBSTITUTION_DB = {
        'dairy': {
            'milk': ['oat milk', 'almond milk', 'soy milk', 'coconut milk', 'rice milk'],
            'cream': ['coconut cream', 'cashew cream', 'oat cream'],
            'butter': ['coconut oil', 'vegan butter', 'applesauce', 'mashed banana'],
            'yogurt': ['coconut yogurt', 'soy yogurt', 'almond yogurt'],
            'cheese': ['nutritional yeast', 'vegan cheese', 'cashew cheese']
        },
        'eggs': {
            'egg': ['flax egg (1 tbsp flax + 3 tbsp water)', 'chia egg', 'mashed banana (1/4 cup)', 'applesauce (1/4 cup)', 'silken tofu (1/4 cup)']
        },
        'nuts': {
            'almonds': ['sunflower seeds', 'pumpkin seeds', 'hemp seeds'],
            'walnuts': ['pecans', 'pumpkin seeds'],
            'cashews': ['sunflower seeds', 'toasted chickpeas'],
            'peanuts': ['sunflower seed butter', 'soy nut butter']
        },
        'gluten': {
            'wheat flour': ['almond flour', 'coconut flour', 'rice flour', 'oat flour', 'gluten-free flour blend'],
            'soy sauce': ['coconut aminos', 'tamari', 'liquid aminos'],
            'pasta': ['gluten-free pasta', 'zucchini noodles', 'rice noodles']
        },
        'soy': {
            'soy sauce': ['coconut aminos', 'liquid aminos'],
            'tofu': ['chickpeas', 'jackfruit', 'paneer (if dairy ok)'],
            'edamame': ['fava beans', 'green peas']
        }
    }
    
    def __init__(self):
        self.substitution_cache = {}
    
    def get_substitutions(self, ingredient: str, allergen: str) -> List[str]:
        """Get substitutions for an ingredient based on allergen"""
        ingredient_lower = ingredient.lower()
        cache_key = f"{ingredient_lower}_{allergen}"
        
        if cache_key in self.substitution_cache:
            return self.substitution_cache[cache_key]
        
        substitutions = []
        
        if allergen in self.SUBSTITUTION_DB:
            for orig, subs in self.SUBSTITUTION_DB[allergen].items():
                if orig in ingredient_lower or ingredient_lower in orig:
                    substitutions.extend(subs)
        
        self.substitution_cache[cache_key] = substitutions
        return substitutions
    
    def generate_recipe_substitutions(self, ingredients_list: str, allergies: List[str]) -> Dict[str, List[str]]:
        """Generate all substitutions needed for a recipe"""
        result = {}
        
        for allergy in allergies:
            result[allergy] = []
            if allergy in self.SUBSTITUTION_DB:
                for orig_ing, subs in self.SUBSTITUTION_DB[allergy].items():
                    if orig_ing.lower() in ingredients_list.lower():
                        result[allergy].append({
                            'original': orig_ing,
                            'substitutes': subs
                        })
        
        return result
    
    def save(self, path: str = "models/trained/substitute_generator.json"):
        """Save substitution database"""
        with open(path, 'w') as f:
            json.dump(self.SUBSTITUTION_DB, f, indent=2)
    
    def load(self, path: str = "models/trained/substitute_generator.json"):
        """Load substitution database"""
        with open(path, 'r') as f:
            self.SUBSTITUTION_DB = json.load(f)