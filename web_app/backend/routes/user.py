"""
User Routes - User preferences and history
"""
from flask import Blueprint, request, jsonify
import json
from datetime import datetime
import sys
sys.path.append('.')

user_bp = Blueprint('user', __name__)

# In-memory storage (replace with database in production)
user_preferences = {}
user_history = {}
user_favorites = {}

@user_bp.route('/preferences', methods=['GET'])
def get_preferences():
    """Get user preferences"""
    user_id = request.args.get('user_id', 'default')
    prefs = user_preferences.get(user_id, {
        'categories': [],
        'allergies': [],
        'max_price': 1000,
        'min_health': 50,
        'age_group': 'adults'
    })
    return jsonify(prefs)

@user_bp.route('/preferences', methods=['POST'])
def save_preferences():
    """Save user preferences"""
    data = request.json
    user_id = data.get('user_id', 'default')
    
    user_preferences[user_id] = {
        'categories': data.get('categories', []),
        'allergies': data.get('allergies', []),
        'max_price': data.get('max_price', 1000),
        'min_health': data.get('min_health', 50),
        'age_group': data.get('age_group', 'adults'),
        'updated_at': datetime.now().isoformat()
    }
    
    return jsonify({'status': 'saved', 'message': 'Preferences updated successfully'})

@user_bp.route('/history', methods=['GET'])
def get_history():
    """Get user viewing history"""
    user_id = request.args.get('user_id', 'default')
    history = user_history.get(user_id, [])
    return jsonify(history)

@user_bp.route('/history', methods=['POST'])
def add_to_history():
    """Add item to user history"""
    data = request.json
    user_id = data.get('user_id', 'default')
    item_id = data.get('item_id')
    
    if not item_id:
        return jsonify({'error': 'item_id required'}), 400
    
    if user_id not in user_history:
        user_history[user_id] = []
    
    # Remove if already exists (to move to front)
    user_history[user_id] = [h for h in user_history[user_id] if h['item_id'] != item_id]
    
    # Add to front
    user_history[user_id].insert(0, {
        'item_id': item_id,
        'timestamp': datetime.now().isoformat()
    })
    
    # Keep only last 50 items
    user_history[user_id] = user_history[user_id][:50]
    
    return jsonify({'status': 'recorded'})

@user_bp.route('/favorites', methods=['GET'])
def get_favorites():
    """Get user favorites"""
    user_id = request.args.get('user_id', 'default')
    favorites = user_favorites.get(user_id, [])
    return jsonify(favorites)

@user_bp.route('/favorites', methods=['POST'])
def add_favorite():
    """Add item to favorites"""
    data = request.json
    user_id = data.get('user_id', 'default')
    item_id = data.get('item_id')
    
    if not item_id:
        return jsonify({'error': 'item_id required'}), 400
    
    if user_id not in user_favorites:
        user_favorites[user_id] = []
    
    if item_id not in user_favorites[user_id]:
        user_favorites[user_id].append(item_id)
    
    return jsonify({'status': 'added', 'favorites': user_favorites[user_id]})

@user_bp.route('/favorites', methods=['DELETE'])
def remove_favorite():
    """Remove item from favorites"""
    data = request.json
    user_id = data.get('user_id', 'default')
    item_id = data.get('item_id')
    
    if not item_id:
        return jsonify({'error': 'item_id required'}), 400
    
    if user_id in user_favorites and item_id in user_favorites[user_id]:
        user_favorites[user_id].remove(item_id)
    
    return jsonify({'status': 'removed', 'favorites': user_favorites.get(user_id, [])})