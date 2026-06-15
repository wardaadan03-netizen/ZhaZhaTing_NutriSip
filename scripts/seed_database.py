#!/usr/bin/env python3
"""
Seed database with initial data
"""
import sys
sys.path.append('.')

import pandas as pd
from pathlib import Path
from loguru import logger

def main():
    logger.info("Seeding database...")
    
    # Create directories
    Path("data/raw").mkdir(parents=True, exist_ok=True)
    Path("data/processed").mkdir(parents=True, exist_ok=True)
    Path("data/external").mkdir(parents=True, exist_ok=True)
    Path("models/trained").mkdir(parents=True, exist_ok=True)
    
    # Create external files
    allergy_df = pd.DataFrame({
        'allergen': ['dairy', 'nuts', 'gluten'],
        'substitute': ['oat milk', 'sunflower seeds', 'rice flour']
    })
    allergy_df.to_csv("data/external/allergy_substitutes.csv", index=False)
    
    ingredient_df = pd.DataFrame({
        'ingredient': ['tomato', 'chicken', 'onion'],
        'synonyms': ['tamatar', 'murghi', 'pyaaz']
    })
    ingredient_df.to_csv("data/external/ingredient_synonyms.csv", index=False)
    
    age_df = pd.DataFrame({
        'age_group': ['child', 'adult', 'senior'],
        'max_caffeine_mg': [50, 400, 200]
    })
    age_df.to_csv("data/external/age_group_mapping.csv", index=False)
    
    logger.info("Database seeded successfully!")

if __name__ == "__main__":
    main()