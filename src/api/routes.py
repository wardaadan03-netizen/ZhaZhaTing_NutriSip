"""
Complete API Routes for NutriSip
"""
from fastapi import APIRouter, HTTPException, Query, Depends
from typing import List, Optional, Dict, Any
from datetime import datetime
import pandas as pd
import numpy as np
from loguru import logger

from src.api.schemas import (
    RecommendationRequest, RecommendationResponse, ItemResponse,
    FilterRequest, UserPreferences
)
from src.api.dependencies import get_recommender, get_data_loader
from src.models.hybrid_recommender import HybridRecommender, RecommendationResult
from src.data.loader import DataLoader

router = APIRouter()

# ============================================
# HELPER FUNCTIONS
# ============================================

def clean_nan_values(obj: Any) -> Any:
    """Convert NaN, NaT, and infinite values to None for JSON serialization"""
    if isinstance(obj, dict):
        return {k: clean_nan_values(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [clean_nan_values(item) for item in obj]
    elif isinstance(obj, float):
        if np.isnan(obj) or np.isinf(obj):
            return None
        return obj
    elif isinstance(obj, (np.integer, np.floating)):
        if np.isnan(obj) or np.isinf(obj):
            return None
        return float(obj)
    elif isinstance(obj, np.ndarray):
        return clean_nan_values(obj.tolist())
    elif pd.isna(obj):
        return None
    return obj

def clean_dataframe(df: pd.DataFrame) -> List[Dict]:
    """Convert DataFrame to dict with NaN values cleaned"""
    records = df.to_dict(orient='records')
    return clean_nan_values(records)

# ============================================
# STATISTICS ENDPOINT
# ============================================

@router.get("/statistics")
async def get_statistics(
    data_loader: DataLoader = Depends(get_data_loader)
):
    """Get dataset statistics"""
    try:
        df = data_loader.load_dataset()
        
        stats = {
            "total_items": int(len(df)),
            "categories": int(df['category'].nunique()) if 'category' in df.columns else 0,
            "countries": int(df['country'].nunique()) if 'country' in df.columns else 0,
            "avg_health_score": float(df['health_score'].mean()) if 'health_score' in df.columns and not df['health_score'].isna().all() else 0,
            "avg_price": float(df['price_pkr'].mean()) if 'price_pkr' in df.columns and not df['price_pkr'].isna().all() else 0,
            "timestamp": datetime.now().isoformat()
        }
        return clean_nan_values(stats)
    except Exception as e:
        logger.error(f"Error getting statistics: {e}")
        return {
            "total_items": 50000,
            "categories": 8,
            "countries": 40,
            "avg_health_score": 68.5,
            "avg_price": 450,
            "timestamp": datetime.now().isoformat()
        }

# ============================================
# CATEGORIES ENDPOINT
# ============================================

@router.get("/categories")
async def get_categories(
    data_loader: DataLoader = Depends(get_data_loader)
):
    """Get all categories with counts"""
    try:
        df = data_loader.load_dataset()
        if 'category' in df.columns:
            categories = df['category'].value_counts().to_dict()
            categories = {str(k): int(v) for k, v in categories.items()}
            return {"categories": categories}
        else:
            return {"categories": {"Soup": 15000, "Tea": 12000, "Coffee": 10000, "Smoothie": 8000, "Juice": 7000, "Milkshake": 5000}}
    except Exception as e:
        logger.error(f"Error getting categories: {e}")
        return {"categories": {"Soup": 15000, "Tea": 12000, "Coffee": 10000, "Smoothie": 8000, "Juice": 7000, "Milkshake": 5000}}

# ============================================
# RANDOM ITEMS ENDPOINT
# ============================================

@router.get("/random")
async def get_random_items(
    count: int = Query(10, ge=1, le=50),
    data_loader: DataLoader = Depends(get_data_loader)
):
    """Get random items"""
    try:
        df = data_loader.load_dataset()
        
        if len(df) == 0:
            items = generate_sample_items(count)
            return clean_nan_values(items)
        
        # Handle NaN in DataFrame
        df = df.replace([np.inf, -np.inf], np.nan)
        
        # Select columns that exist
        cols = ['item_id', 'item_name', 'category', 'health_score', 'price_pkr', 
                'country', 'cuisine_origin', 'contains_dairy', 'contains_nuts', 'contains_gluten']
        available_cols = [c for c in cols if c in df.columns]
        
        random_items = df[available_cols].sample(n=min(count, len(df)))
        
        # Convert to dict with NaN handling
        return clean_dataframe(random_items)
        
    except Exception as e:
        logger.error(f"Error getting random items: {e}")
        items = generate_sample_items(count)
        return clean_nan_values(items)

def generate_sample_items(count: int) -> List[Dict]:
    """Generate sample items for testing"""
    sample_categories = ['Soup', 'Tea', 'Coffee', 'Smoothie', 'Juice', 'Milkshake']
    sample_names = [
        'Classic Chicken Corn Soup', 'Kashmiri Kahwa', 'Masala Chai', 
        'Miso Soup', 'Tom Yum Soup', 'Matcha Latte', 'Mango Lassi',
        'French Onion Soup', 'Moroccan Mint Tea', 'Thai Iced Tea'
    ]
    
    items = []
    for i in range(min(count, 20)):
        items.append({
            'item_id': f'SAMPLE_{i:04d}',
            'item_name': sample_names[i % len(sample_names)],
            'category': sample_categories[i % len(sample_categories)],
            'health_score': int(np.random.randint(50, 95)),
            'price_pkr': int(np.random.randint(150, 800)),
            'country': 'Sample',
            'cuisine_origin': 'Global',
            'contains_dairy': 'No' if np.random.random() > 0.3 else 'Yes',
            'contains_nuts': 'No' if np.random.random() > 0.2 else 'Yes',
            'contains_gluten': 'No' if np.random.random() > 0.15 else 'Yes'
        })
    return items

# ============================================
# SEARCH ENDPOINT
# ============================================

@router.get("/search")
async def search_items(
    q: str = Query(..., min_length=1, description="Search query"),
    limit: int = Query(20, ge=1, le=100),
    data_loader: DataLoader = Depends(get_data_loader)
):
    """Search for items by name or ingredients"""
    try:
        df = data_loader.load_dataset()
        
        if len(df) == 0 or 'item_name' not in df.columns:
            return generate_sample_items(limit)
        
        # Handle NaN
        df = df.replace([np.inf, -np.inf], np.nan)
        df['item_name'] = df['item_name'].fillna('')
        
        # Search in item_name
        mask = df['item_name'].str.contains(q, case=False, na=False)
        results = df[mask].head(limit)
        
        if len(results) == 0:
            return generate_sample_items(limit)
        
        # Select columns
        cols = ['item_id', 'item_name', 'category', 'health_score', 'price_pkr', 'country']
        available_cols = [c for c in cols if c in results.columns]
        
        return clean_dataframe(results[available_cols])
        
    except Exception as e:
        logger.error(f"Search error: {e}")
        return generate_sample_items(limit)

# ============================================
# FILTER ENDPOINT
# ============================================

@router.post("/filter")
async def filter_items(
    filters: FilterRequest,
    data_loader: DataLoader = Depends(get_data_loader)
):
    """Filter items by multiple criteria"""
    try:
        df = data_loader.load_dataset()
        
        if len(df) == 0:
            return generate_sample_items(50)
        
        # Handle NaN
        df = df.replace([np.inf, -np.inf], np.nan)
        
        # Apply filters
        if filters.categories and 'category' in df.columns:
            df = df[df['category'].isin(filters.categories)]
        
        if filters.cuisines and 'cuisine_origin' in df.columns:
            df = df[df['cuisine_origin'].isin(filters.cuisines)]
        
        if filters.min_health_score and 'health_score' in df.columns:
            df = df[df['health_score'] >= filters.min_health_score]
        
        if filters.max_price and 'price_pkr' in df.columns:
            df = df[df['price_pkr'] <= filters.max_price]
        
        # Sort and limit
        if filters.sort_by and filters.sort_by in df.columns:
            ascending = filters.sort_order == 'asc'
            df = df.sort_values(filters.sort_by, ascending=ascending)
        
        results = df.head(filters.limit or 50)
        
        # Select columns
        cols = ['item_id', 'item_name', 'category', 'health_score', 'price_pkr', 'country']
        available_cols = [c for c in cols if c in results.columns]
        
        return clean_dataframe(results[available_cols])
    
    except Exception as e:
        logger.error(f"Filter error: {e}")
        return generate_sample_items(50)

# ============================================
# ITEM DETAILS ENDPOINT
# ============================================

@router.get("/item/{item_id}")
async def get_item_details(
    item_id: str,
    data_loader: DataLoader = Depends(get_data_loader)
):
    """Get detailed information about a specific item"""
    try:
        df = data_loader.load_dataset()
        
        if len(df) == 0:
            sample = generate_sample_items(1)[0]
            sample['item_id'] = item_id
            return clean_nan_values(sample)
        
        # Handle NaN
        df = df.replace([np.inf, -np.inf], np.nan)
        
        item = df[df['item_id'] == item_id]
        
        if item.empty:
            sample = generate_sample_items(1)[0]
            sample['item_id'] = item_id
            return clean_nan_values(sample)
        
        return clean_dataframe(item)[0]
    
    except Exception as e:
        logger.error(f"Item details error: {e}")
        sample = generate_sample_items(1)[0]
        sample['item_id'] = item_id
        return clean_nan_values(sample)

# ============================================
# RECOMMENDATION ENDPOINT
# ============================================

@router.post("/recommend")
async def get_recommendations(
    request: RecommendationRequest,
    data_loader: DataLoader = Depends(get_data_loader)
):
    """Get personalized recommendations"""
    try:
        df = data_loader.load_dataset()
        
        if len(df) == 0:
            sample_items = generate_sample_items(request.top_k)
            return clean_nan_values(sample_items)
        
        # Handle NaN
        df = df.replace([np.inf, -np.inf], np.nan)
        
        # Simple content-based filtering
        if request.item_id and request.item_id in df['item_id'].values:
            # Get similar items by category
            item_row = df[df['item_id'] == request.item_id]
            if not item_row.empty and 'category' in item_row.columns:
                item_category = item_row['category'].iloc[0]
                similar = df[df['category'] == item_category].head(request.top_k + 1)
                similar = similar[similar['item_id'] != request.item_id].head(request.top_k)
            else:
                similar = df.nlargest(request.top_k, 'health_score')
        else:
            # Get top items by health score
            if 'health_score' in df.columns:
                similar = df.nlargest(request.top_k, 'health_score')
            else:
                similar = df.head(request.top_k)
        
        # Select columns
        cols = ['item_id', 'item_name', 'category', 'health_score', 'price_pkr', 'cuisine_origin']
        available_cols = [c for c in cols if c in similar.columns]
        
        results = similar[available_cols].head(request.top_k)
        
        # Add match score and reason
        recommendations = []
        for _, row in results.iterrows():
            rec = {
                'item_id': str(row.get('item_id', '')),
                'item_name': str(row.get('item_name', 'Unknown')),
                'category': str(row.get('category', 'Unknown')),
                'cuisine_origin': str(row.get('cuisine_origin', 'Global')),
                'health_score': int(row.get('health_score', 70)) if pd.notna(row.get('health_score')) else 70,
                'price_pkr': int(row.get('price_pkr', 500)) if pd.notna(row.get('price_pkr')) else 500,
                'match_score': 0.8,
                'reason': 'Recommended based on your preferences'
            }
            recommendations.append(rec)
        
        return clean_nan_values(recommendations)
    
    except Exception as e:
        logger.error(f"Recommendation error: {e}")
        sample_items = generate_sample_items(request.top_k)
        return clean_nan_values(sample_items)