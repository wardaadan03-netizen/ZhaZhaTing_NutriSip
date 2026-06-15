"""
Filter Routes - Advanced filtering system
"""
from flask import Blueprint, request, jsonify
import sys
import numpy as np
import pandas as pd
sys.path.append('.')

from src.data.loader import DataLoader
from src.models.allergy_filter import AllergyFilter

filter_bp = Blueprint('filter', __name__)

# Initialize
data_loader = DataLoader()
df = data_loader.load_dataset()
allergy_filter = AllergyFilter(df)

def clean_for_json(obj):
    """Convert NaN/Inf values to None for JSON serialization"""
    if isinstance(obj, dict):
        return {k: clean_for_json(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [clean_for_json(item) for item in obj]
    elif isinstance(obj, float):
        if np.isnan(obj) or np.isinf(obj):
            return None
        return obj
    elif pd.isna(obj):
        return None
    return obj

@filter_bp.route('', methods=['POST'])
def filter_items():
    """Advanced filter items by multiple criteria"""
    data = request.json
    
    try:
        filtered_df = df.copy()
        
        # Category filter
        categories = data.get('categories', [])
        if categories and 'category' in filtered_df.columns:
            filtered_df = filtered_df[filtered_df['category'].isin(categories)]
        
        # Cuisine filter
        cuisines = data.get('cuisines', [])
        if cuisines and 'cuisine_origin' in filtered_df.columns:
            filtered_df = filtered_df[filtered_df['cuisine_origin'].isin(cuisines)]
        
        # Health score range
        min_health = data.get('min_health_score', 0)
        max_health = data.get('max_health_score', 100)
        if 'health_score' in filtered_df.columns:
            filtered_df = filtered_df[(filtered_df['health_score'] >= min_health) & (filtered_df['health_score'] <= max_health)]
        
        # Price range
        min_price = data.get('min_price', 0)
        max_price = data.get('max_price', 5000)
        if 'price_pkr' in filtered_df.columns:
            filtered_df = filtered_df[(filtered_df['price_pkr'] >= min_price) & (filtered_df['price_pkr'] <= max_price)]
        
        # Prep time filter
        max_prep_time = data.get('max_prep_time', None)
        if max_prep_time and 'preparation_time_minutes' in filtered_df.columns:
            filtered_df = filtered_df[filtered_df['preparation_time_minutes'] <= max_prep_time]
        
        # Dietary filters
        dietary = data.get('dietary', [])
        if 'dairy_free' in dietary and 'contains_dairy' in filtered_df.columns:
            filtered_df = filtered_df[filtered_df['contains_dairy'] != 'Yes']
        if 'nut_free' in dietary and 'contains_nuts' in filtered_df.columns:
            filtered_df = filtered_df[filtered_df['contains_nuts'] != 'Yes']
        if 'gluten_free' in dietary and 'contains_gluten' in filtered_df.columns:
            filtered_df = filtered_df[filtered_df['contains_gluten'] != 'Yes']
        
        # Sort
        sort_by = data.get('sort_by', 'health_score')
        if sort_by in filtered_df.columns:
            if sort_by == 'price_pkr':
                filtered_df = filtered_df.sort_values('price_pkr', ascending=True)
            elif sort_by == 'price_pkr_desc':
                filtered_df = filtered_df.sort_values('price_pkr', ascending=False)
            else:
                filtered_df = filtered_df.sort_values(sort_by, ascending=False)
        
        # Limit
        limit = data.get('limit', 50)
        results = filtered_df.head(limit)
        
        # Select columns
        cols = ['item_id', 'item_name', 'category', 'health_score', 'price_pkr', 'country', 'cuisine_origin']
        available_cols = [c for c in cols if c in results.columns]
        
        return jsonify(clean_for_json(results[available_cols].to_dict(orient='records')))
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@filter_bp.route('/allergies', methods=['GET'])
def get_allergy_options():
    """Get available allergy options with substitutes"""
    return jsonify({
        'allergies': ['dairy', 'nuts', 'gluten', 'soy', 'eggs'],
        'substitutes': {
            'dairy': 'oat milk, almond milk, coconut milk',
            'nuts': 'sunflower seeds, pumpkin seeds',
            'gluten': 'rice flour, almond flour',
            'soy': 'coconut aminos',
            'eggs': 'flax egg (1 tbsp flax + 3 tbsp water)'
        }
    })