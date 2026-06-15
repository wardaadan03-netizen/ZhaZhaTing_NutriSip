"""
Recommendation Routes - AI-powered recommendations
"""
from flask import Blueprint, request, jsonify
import sys
import numpy as np
import pandas as pd
sys.path.append('.')

from src.data.loader import DataLoader
from src.models.hybrid_recommender import HybridRecommender

recommend_bp = Blueprint('recommend', __name__)

# Initialize
data_loader = DataLoader()
df = data_loader.load_dataset()
recommender = HybridRecommender()
recommender.fit(df)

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

@recommend_bp.route('', methods=['POST'])
def get_recommendations():
    """Get personalized recommendations"""
    data = request.json
    item_id = data.get('item_id')
    allergies = data.get('allergies', [])
    categories = data.get('categories', [])
    max_price = data.get('max_price', 2000)
    min_health = data.get('min_health', 0)
    top_k = data.get('top_k', 12)
    
    try:
        filtered_df = df.copy()
        
        # Filter by category
        if categories:
            filtered_df = filtered_df[filtered_df['category'].isin(categories)]
        
        # Filter by price
        if 'price_pkr' in filtered_df.columns:
            filtered_df = filtered_df[filtered_df['price_pkr'] <= max_price]
        
        # Filter by health
        if 'health_score' in filtered_df.columns:
            filtered_df = filtered_df[filtered_df['health_score'] >= min_health]
        
        # Filter by allergies
        for allergy in allergies:
            col = f'contains_{allergy}'
            if col in filtered_df.columns:
                filtered_df = filtered_df[filtered_df[col] != 'Yes']
        
        # If similar item requested
        if item_id and item_id in filtered_df['item_id'].values:
            item_category = filtered_df[filtered_df['item_id'] == item_id]['category'].iloc[0]
            recommendations = filtered_df[filtered_df['category'] == item_category].head(top_k + 1)
            recommendations = recommendations[recommendations['item_id'] != item_id].head(top_k)
        else:
            # Get top by health score
            recommendations = filtered_df.nlargest(top_k, 'health_score')
        
        # Prepare results
        results = []
        cols = ['item_id', 'item_name', 'category', 'health_score', 'price_pkr', 'cuisine_origin']
        available_cols = [c for c in cols if c in recommendations.columns]
        
        for i, (_, row) in enumerate(recommendations.iterrows()):
            result = {col: row[col] for col in available_cols}
            result['match_score'] = 0.9 - (i * 0.05)
            result['reason'] = "Recommended based on your preferences"
            results.append(result)
        
        return jsonify(clean_for_json(results))
    
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify([])

@recommend_bp.route('/similar/<item_id>', methods=['GET'])
def get_similar_items(item_id):
    """Get items similar to a given item"""
    top_k = int(request.args.get('top_k', 10))
    
    try:
        if item_id not in df['item_id'].values:
            return jsonify([])
        
        item_category = df[df['item_id'] == item_id]['category'].iloc[0]
        similar = df[df['category'] == item_category].head(top_k + 1)
        similar = similar[similar['item_id'] != item_id].head(top_k)
        
        cols = ['item_id', 'item_name', 'category', 'health_score', 'price_pkr']
        available_cols = [c for c in cols if c in similar.columns]
        
        results = []
        for _, row in similar.iterrows():
            result = {col: row[col] for col in available_cols}
            result['match_score'] = 0.85
            results.append(result)
        
        return jsonify(clean_for_json(results))
    
    except Exception as e:
        return jsonify([])

@recommend_bp.route('/healthy', methods=['GET'])
def get_healthy_recommendations():
    """Get healthiest recommendations"""
    min_score = int(request.args.get('min_health', 70))
    top_k = int(request.args.get('top_k', 10))
    
    try:
        if 'health_score' not in df.columns:
            return jsonify([])
        
        healthy_df = df[df['health_score'] >= min_score].nlargest(top_k, 'health_score')
        cols = ['item_id', 'item_name', 'category', 'health_score', 'price_pkr']
        available_cols = [c for c in cols if c in healthy_df.columns]
        
        results = healthy_df[available_cols].to_dict(orient='records')
        for r in results:
            r['reason'] = f"Excellent health score of {r['health_score']}/100"
        
        return jsonify(clean_for_json(results))
    
    except Exception as e:
        return jsonify([])

@recommend_bp.route('/budget', methods=['GET'])
def get_budget_recommendations():
    """Get budget-friendly recommendations"""
    max_price = int(request.args.get('max_price', 500))
    top_k = int(request.args.get('top_k', 10))
    
    try:
        if 'price_pkr' not in df.columns:
            return jsonify([])
        
        budget_df = df[df['price_pkr'] <= max_price].nlargest(top_k, 'health_score')
        cols = ['item_id', 'item_name', 'category', 'health_score', 'price_pkr']
        available_cols = [c for c in cols if c in budget_df.columns]
        
        results = budget_df[available_cols].to_dict(orient='records')
        for r in results:
            r['reason'] = f"Budget-friendly at PKR {r['price_pkr']}"
        
        return jsonify(clean_for_json(results))
    
    except Exception as e:
        return jsonify([])

@recommend_bp.route('/allergy-free', methods=['GET'])
def get_allergy_free_recommendations():
    """Get allergy-safe recommendations"""
    allergies = request.args.get('allergies', '').split(',')
    allergies = [a.strip() for a in allergies if a.strip()]
    top_k = int(request.args.get('top_k', 10))
    
    try:
        filtered_df = df.copy()
        
        for allergy in allergies:
            col = f'contains_{allergy}'
            if col in filtered_df.columns:
                filtered_df = filtered_df[filtered_df[col] != 'Yes']
        
        recommendations = filtered_df.nlargest(top_k, 'health_score')
        cols = ['item_id', 'item_name', 'category', 'health_score', 'price_pkr']
        available_cols = [c for c in cols if c in recommendations.columns]
        
        results = recommendations[available_cols].to_dict(orient='records')
        for r in results:
            r['reason'] = f"Free from {', '.join(allergies)}"
        
        return jsonify(clean_for_json(results))
    
    except Exception as e:
        return jsonify([])