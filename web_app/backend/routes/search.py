"""
Search Routes - Search functionality
"""
from flask import Blueprint, request, jsonify
import sys
import numpy as np
import pandas as pd
sys.path.append('.')

from src.data.loader import DataLoader

search_bp = Blueprint('search', __name__)

# Initialize
data_loader = DataLoader()
df = data_loader.load_dataset()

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

@search_bp.route('', methods=['GET'])
def search():
    """Search items by query"""
    query = request.args.get('q', '')
    category = request.args.get('category', None)
    country = request.args.get('country', None)
    limit = int(request.args.get('limit', 20))
    
    if not query or len(query) < 2:
        return jsonify([])
    
    try:
        if 'item_name' not in df.columns:
            return jsonify([])
        
        # Search in item_name
        mask = df['item_name'].str.contains(query, case=False, na=False)
        results = df[mask].copy()
        
        # Apply category filter
        if category and 'category' in results.columns:
            results = results[results['category'].str.lower() == category.lower()]
        
        # Apply country filter
        if country and 'country' in results.columns:
            results = results[results['country'].str.lower() == country.lower()]
        
        # Add relevance score
        results['relevance_score'] = results['item_name'].apply(
            lambda x: calculate_relevance(str(x), query)
        )
        results = results.sort_values('relevance_score', ascending=False)
        
        # Select columns
        cols = ['item_id', 'item_name', 'category', 'health_score', 'price_pkr', 'country']
        available_cols = [c for c in cols if c in results.columns]
        
        return jsonify(clean_for_json(results[available_cols].head(limit).to_dict(orient='records')))
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify([])

def calculate_relevance(text, query):
    """Calculate relevance score for search results"""
    if pd.isna(text):
        return 0.0
    
    text_lower = str(text).lower()
    query_lower = query.lower()
    
    # Exact match gets highest score
    if query_lower == text_lower:
        return 1.0
    
    # Contains match
    if query_lower in text_lower:
        return 0.8
    
    # Word match
    words = query_lower.split()
    matches = sum(1 for word in words if word in text_lower)
    
    return matches / len(words) if words else 0.0

@search_bp.route('/advanced', methods=['POST'])
def advanced_search():
    """Advanced search with multiple filters"""
    data = request.json
    query = data.get('query', '')
    categories = data.get('categories', [])
    cuisines = data.get('cuisines', [])
    min_health = data.get('min_health', 0)
    max_health = data.get('max_health', 100)
    min_price = data.get('min_price', 0)
    max_price = data.get('max_price', 5000)
    
    try:
        results = df.copy()
        
        # Text search
        if query and len(query) >= 2 and 'item_name' in results.columns:
            results = results[results['item_name'].str.contains(query, case=False, na=False)]
        
        # Category filter
        if categories and 'category' in results.columns:
            results = results[results['category'].isin(categories)]
        
        # Cuisine filter
        if cuisines and 'cuisine_origin' in results.columns:
            results = results[results['cuisine_origin'].isin(cuisines)]
        
        # Health filter
        if 'health_score' in results.columns:
            results = results[(results['health_score'] >= min_health) & (results['health_score'] <= max_health)]
        
        # Price filter
        if 'price_pkr' in results.columns:
            results = results[(results['price_pkr'] >= min_price) & (results['price_pkr'] <= max_price)]
        
        # Select columns
        cols = ['item_id', 'item_name', 'category', 'health_score', 'price_pkr', 'country']
        available_cols = [c for c in cols if c in results.columns]
        
        return jsonify(clean_for_json(results[available_cols].head(50).to_dict(orient='records')))
    
    except Exception as e:
        return jsonify([])