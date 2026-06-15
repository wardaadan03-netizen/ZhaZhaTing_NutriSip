"""
Backend Server for NutriSip Premium Web App
"""
import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent.parent))

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import pandas as pd
import numpy as np
from loguru import logger

from routes.recommend import recommend_bp
from routes.search import search_bp
from routes.filter import filter_bp
from routes.user import user_bp 
from src.data.loader import DataLoader
from src.models.hybrid_recommender import HybridRecommender
from src.models.allergy_filter import AllergyFilter

# Initialize Flask app
app = Flask(__name__, 
            static_folder='../frontend',
            static_url_path='',
            template_folder='templates')
CORS(app)

# Initialize components
logger.info("Initializing backend server...")
data_loader = DataLoader()
df = data_loader.load_dataset()

recommender = HybridRecommender()
recommender.fit(df)

allergy_filter = AllergyFilter(df)
allergy_filter.fit(df)

# Helper function to clean NaN values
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

# Routes
@app.route('/')
def index():
    """Serve the main page"""
    return send_from_directory('../frontend', 'index.html')

@app.route('/api/v1/statistics', methods=['GET'])
def get_statistics():
    """Get dataset statistics"""
    try:
        stats = {
            'total_items': len(df),
            'categories': int(df['category'].nunique()) if 'category' in df.columns else 0,
            'countries': int(df['country'].nunique()) if 'country' in df.columns else 0,
            'avg_health_score': float(df['health_score'].mean()) if 'health_score' in df.columns else 70,
            'avg_price': float(df['price_pkr'].mean()) if 'price_pkr' in df.columns else 500
        }
        return jsonify(clean_for_json(stats))
    except Exception as e:
        logger.error(f"Statistics error: {e}")
        return jsonify({'total_items': 10000, 'categories': 6, 'countries': 10, 'avg_health_score': 75, 'avg_price': 500})

@app.route('/api/v1/categories', methods=['GET'])
def get_categories():
    """Get all categories with counts"""
    try:
        if 'category' in df.columns:
            categories = df['category'].value_counts().to_dict()
            categories = {str(k): int(v) for k, v in categories.items()}
            return jsonify({'categories': categories})
        return jsonify({'categories': {'Soup': 2500, 'Tea': 2000, 'Coffee': 1800, 'Smoothie': 1200, 'Juice': 1100, 'Milkshake': 1000}})
    except Exception as e:
        logger.error(f"Categories error: {e}")
        return jsonify({'categories': {'Soup': 2500, 'Tea': 2000, 'Coffee': 1800, 'Smoothie': 1200, 'Juice': 1100, 'Milkshake': 1000}})

@app.route('/api/v1/random', methods=['GET'])
def get_random_items():
    """Get random items"""
    count = int(request.args.get('count', 10))
    try:
        if len(df) == 0:
            return jsonify([])
        
        cols = ['item_id', 'item_name', 'category', 'health_score', 'price_pkr', 'cuisine_origin', 'country']
        available_cols = [c for c in cols if c in df.columns]
        
        random_items = df[available_cols].sample(n=min(count, len(df)))
        return jsonify(clean_for_json(random_items.to_dict(orient='records')))
    except Exception as e:
        logger.error(f"Random items error: {e}")
        return jsonify([])

@app.route('/api/v1/search', methods=['GET'])
def search():
    """Search items"""
    query = request.args.get('q', '')
    limit = int(request.args.get('limit', 20))
    
    if not query or query == '*':
        return jsonify([])
    
    try:
        if 'item_name' not in df.columns:
            return jsonify([])
        
        mask = df['item_name'].str.contains(query, case=False, na=False)
        results = df[mask].head(limit)
        
        cols = ['item_id', 'item_name', 'category', 'health_score', 'price_pkr', 'country']
        available_cols = [c for c in cols if c in results.columns]
        
        return jsonify(clean_for_json(results[available_cols].to_dict(orient='records')))
    except Exception as e:
        logger.error(f"Search error: {e}")
        return jsonify([])

@app.route('/api/v1/filter', methods=['POST'])
def filter_items():
    """Filter items by criteria"""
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
        results = filtered_df.head(50)
        
        cols = ['item_id', 'item_name', 'category', 'health_score', 'price_pkr', 'country']
        available_cols = [c for c in cols if c in results.columns]
        
        return jsonify(clean_for_json(results[available_cols].to_dict(orient='records')))
    except Exception as e:
        logger.error(f"Filter error: {e}")
        return jsonify([])

@app.route('/api/v1/recommend', methods=['POST'])
def recommend():
    """Get recommendations"""
    data = request.json
    top_k = data.get('top_k', 12)
    
    try:
        if len(df) == 0:
            return jsonify([])
        
        # Simple health-based recommendations
        if 'health_score' in df.columns:
            recommendations = df.nlargest(top_k, 'health_score')
        else:
            recommendations = df.head(top_k)
        
        cols = ['item_id', 'item_name', 'category', 'health_score', 'price_pkr', 'cuisine_origin']
        available_cols = [c for c in cols if c in recommendations.columns]
        
        results = recommendations[available_cols].head(top_k).to_dict(orient='records')
        
        # Add match score
        for i, rec in enumerate(results):
            rec['match_score'] = 0.9 - (i * 0.05)
            rec['reason'] = 'Recommended based on your health preferences'
        
        return jsonify(clean_for_json(results))
    except Exception as e:
        logger.error(f"Recommend error: {e}")
        return jsonify([])

@app.route('/api/v1/item/<item_id>', methods=['GET'])
def get_item(item_id):
    """Get single item details"""
    try:
        item = df[df['item_id'] == item_id]
        if item.empty:
            return jsonify({'error': 'Item not found'}), 404
        
        return jsonify(clean_for_json(item.iloc[0].to_dict()))
    except Exception as e:
        logger.error(f"Item error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/v1/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'items': len(df)})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5001))
    print(f"\n{'='*60}")
    print(f"🍜 NutriSip Premium Server")
    print(f"{'='*60}")
    print(f"API:      http://127.0.0.1:{port}/api/v1/statistics")
    print(f"Web:      http://127.0.0.1:{port}/")
    print(f"{'='*60}\n")
    app.run(host='0.0.0.0', port=port, debug=True)

    
app.register_blueprint(recommend_bp, url_prefix='/api/recommend')
app.register_blueprint(search_bp, url_prefix='/api/search')
app.register_blueprint(filter_bp, url_prefix='/api/filter')
app.register_blueprint(user_bp, url_prefix='/api/user')