"""
Complete Data Loader Module - Handles all data loading operations
"""
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Optional, Dict, List, Tuple
import json
import pickle
from loguru import logger
import hashlib
from datetime import datetime

class DataLoader:
    """
    Main data loader class for NutriSip dataset
    Handles loading from CSV, Parquet, SQL, and cache
    """
    
    def __init__(self, data_path: str = "data/", use_cache: bool = True):
        """
        Initialize DataLoader
        
        Args:
            data_path: Root data directory path
            use_cache: Whether to use cached DataFrames
        """
        self.data_path = Path(data_path)
        self.raw_path = self.data_path / "raw"
        self.processed_path = self.data_path / "processed"
        self.external_path = self.data_path / "external"
        self.cache_path = self.data_path / "cache"
        
        # Create directories if they don't exist
        for path in [self.raw_path, self.processed_path, self.external_path, self.cache_path]:
            path.mkdir(parents=True, exist_ok=True)
        
        self.use_cache = use_cache
        self._cache = {}
        
        logger.info(f"DataLoader initialized with data_path: {data_path}")
    
    def _find_csv_file(self) -> Optional[Path]:
        """Find any CSV file in the raw directory"""
        csv_files = list(self.raw_path.glob("*.csv"))
        if csv_files:
            return csv_files[0]
        return None
    
    def load_dataset(self, 
                    sample_size: Optional[int] = None,
                    use_processed: bool = True,
                    force_reload: bool = False) -> pd.DataFrame:
        """
        Load the main NutriSip dataset
        
        Args:
            sample_size: If provided, load only N random rows
            use_processed: If True, load processed Parquet; if False, load raw CSV
            force_reload: Ignore cache and reload from source
            
        Returns:
            DataFrame with loaded data
        """
        cache_key = f"dataset_{use_processed}_{sample_size}"
        
        # Check cache
        if not force_reload and self.use_cache and cache_key in self._cache:
            logger.info(f"Returning cached dataset: {cache_key}")
            return self._cache[cache_key].copy()
        
        # Determine file path
        df = None
        
        # Try to load processed parquet first
        if use_processed:
            parquet_path = self.processed_path / "cleaned_dataset.parquet"
            if parquet_path.exists():
                df = pd.read_parquet(parquet_path)
                logger.info(f"Loaded parquet from {parquet_path}")
        
        # If no processed data, try to load any CSV
        if df is None:
            csv_path = self._find_csv_file()
            if csv_path:
                df = pd.read_csv(csv_path, low_memory=False)
                logger.info(f"Loaded CSV from {csv_path}")
            else:
                # No data found, create sample data
                logger.warning("No dataset found. Creating sample data...")
                df = self._create_sample_dataset()
        
        # Apply sample if requested
        if sample_size and sample_size < len(df):
            df = df.sample(n=sample_size, random_state=42)
            logger.info(f"Sampled {sample_size} rows")
        
        # Cache the result
        if self.use_cache:
            self._cache[cache_key] = df.copy()
        
        logger.info(f"Dataset shape: {df.shape}")
        return df
    
    def _create_sample_dataset(self) -> pd.DataFrame:
        """Create a sample dataset if no real data exists"""
        np.random.seed(42)
        n_samples = 5000
        
        df = pd.DataFrame({
            'item_id': [f'ITEM_{i:05d}' for i in range(n_samples)],
            'item_name': [f'Recipe_{i}' for i in range(n_samples)],
            'category': np.random.choice(['Soup', 'Tea', 'Coffee', 'Smoothie', 'Juice', 'Milkshake'], n_samples),
            'subcategory': np.random.choice(['Traditional', 'Modern', 'Classic'], n_samples),
            'cuisine_origin': np.random.choice(['Pakistani', 'Indian', 'Japanese', 'Chinese', 'Thai', 'Italian', 'Mexican'], n_samples),
            'country': np.random.choice(['Pakistan', 'India', 'Japan', 'China', 'Thailand', 'Italy', 'Mexico'], n_samples),
            'health_score': np.random.randint(30, 100, n_samples),
            'price_pkr': np.random.randint(100, 1500, n_samples),
            'calories_per_serving': np.random.randint(50, 600, n_samples),
            'sugar_g_per_serving': np.random.randint(0, 35, n_samples),
            'protein_g': np.random.randint(0, 25, n_samples),
            'caffeine_mg': np.random.randint(0, 120, n_samples),
            'preparation_time_minutes': np.random.randint(5, 90, n_samples),
            'difficulty_level': np.random.choice(['Easy', 'Medium', 'Hard'], n_samples),
            'contains_dairy': np.random.choice(['Yes', 'No'], n_samples),
            'contains_nuts': np.random.choice(['Yes', 'No'], n_samples),
            'contains_gluten': np.random.choice(['Yes', 'No'], n_samples),
            'flavor_notes': np.random.choice(['sweet, creamy', 'spicy, savory', 'fruity, fresh', 'earthy, rich'], n_samples),
            'sweetness_level': np.random.randint(1, 10, n_samples),
            'spiciness_level': np.random.randint(1, 10, n_samples)
        })
        
        # Save sample dataset for future use
        sample_path = self.raw_path / "sample_dataset.csv"
        df.to_csv(sample_path, index=False)
        logger.info(f"Created sample dataset at {sample_path}")
        
        return df
    
    def load_external_data(self, filename: str, force_reload: bool = False) -> pd.DataFrame:
        """
        Load external mapping/data files
        
        Args:
            filename: Name of file in external directory
            force_reload: Ignore cache
            
        Returns:
            DataFrame with external data
        """
        cache_key = f"external_{filename}"
        
        if not force_reload and self.use_cache and cache_key in self._cache:
            return self._cache[cache_key].copy()
        
        file_path = self.external_path / filename
        
        if not file_path.exists():
            logger.warning(f"External file {filename} not found, creating default")
            return self._create_default_external(filename)
        
        df = pd.read_csv(file_path)
        self._cache[cache_key] = df.copy()
        
        return df
    
    def _create_default_external(self, filename: str) -> pd.DataFrame:
        """Create default external data files if they don't exist"""
        
        if filename == "allergy_substitutes.csv":
            data = {
                "allergen": ["dairy", "dairy", "nuts", "gluten", "eggs", "soy"],
                "original_ingredient": ["milk", "cream", "almonds", "wheat flour", "eggs", "soy sauce"],
                "substitute_ingredient": ["oat milk", "coconut cream", "sunflower seeds", "rice flour", "flax egg", "coconut aminos"],
                "substitution_ratio": ["1:1", "1:1", "1:1", "1:1", "1 egg=1 tbsp flax+3 tbsp water", "1:1"],
                "notes": ["Unsweetened works best", "Adds slight coconut flavor", "Toast for better flavor", "Add xanthan gum", "Let rest for 15min", "Similar umami flavor"]
            }
            df = pd.DataFrame(data)
            
        elif filename == "ingredient_synonyms.csv":
            data = {
                "canonical_name": ["tomato", "chicken", "onion", "garlic", "ginger", "coconut_milk"],
                "synonyms": [
                    "roma tomato,cherry tomato,plum tomato,tamatar",
                    "chicken breast,chicken thigh,murghi,broiler chicken",
                    "pyaaz,red onion,yellow onion,shallot",
                    "lahsun,garlic clove,minced garlic",
                    "adrak,fresh ginger,ginger paste",
                    "coconut cream,coconut milk (canned),nariyal ka doodh"
                ]
            }
            df = pd.DataFrame(data)
            
        elif filename == "age_group_mapping.csv":
            data = {
                "age_group": ["infant_0_1", "toddler_1_3", "child_4_8", "preteen_9_12", 
                             "teen_13_17", "young_adult_18_25", "adult_26_40", 
                             "middle_age_41_60", "senior_60_plus"],
                "min_age": [0, 1, 4, 9, 13, 18, 26, 41, 60],
                "max_age": [1, 3, 8, 12, 17, 25, 40, 60, 120],
                "caffeine_limit_mg": [0, 0, 50, 100, 150, 300, 400, 400, 300],
                "sugar_limit_g": [0, 10, 15, 20, 25, 35, 35, 30, 25]
            }
            df = pd.DataFrame(data)
        else:
            raise ValueError(f"Unknown external file: {filename}")
        
        # Save the created file
        file_path = self.external_path / filename
        df.to_csv(file_path, index=False)
        logger.info(f"Created default {filename}")
        
        return df
    
    def load_item_by_id(self, item_id: str) -> Optional[pd.Series]:
        """Load a single item by its ID"""
        df = self.load_dataset()
        item = df[df['item_id'] == item_id]
        
        if item.empty:
            logger.warning(f"Item {item_id} not found")
            return None
        
        return item.iloc[0]
    
    def load_items_by_category(self, category: str) -> pd.DataFrame:
        """Load all items in a specific category"""
        df = self.load_dataset()
        return df[df['category'].str.lower() == category.lower()]
    
    def load_items_by_country(self, country: str) -> pd.DataFrame:
        """Load all items from a specific country"""
        df = self.load_dataset()
        return df[df['country'].str.lower() == country.lower()]
    
    def load_healthy_items(self, min_health_score: int = 70) -> pd.DataFrame:
        """Load items with health score above threshold"""
        df = self.load_dataset()
        return df[df['health_score'] >= min_health_score]
    
    def load_allergy_free_items(self, allergies: List[str]) -> pd.DataFrame:
        """Load items free from specified allergies"""
        df = self.load_dataset()
        
        for allergy in allergies:
            col_name = f'contains_{allergy}'
            if col_name in df.columns:
                df = df[df[col_name] != 'Yes']
            else:
                logger.warning(f"Allergy column {col_name} not found")
        
        return df
    
    def get_statistics(self) -> Dict:
        """Get comprehensive dataset statistics"""
        df = self.load_dataset()
        
        # Handle NaN values for statistics
        health_mean = df['health_score'].mean() if 'health_score' in df.columns and not df['health_score'].isna().all() else 70
        price_mean = df['price_pkr'].mean() if 'price_pkr' in df.columns and not df['price_pkr'].isna().all() else 500
        
        stats = {
            "total_items": len(df),
            "total_columns": len(df.columns),
            "categories": df['category'].value_counts().to_dict() if 'category' in df.columns else {},
            "countries": df['country'].value_counts().head(20).to_dict() if 'country' in df.columns else {},
            "health_score_stats": {
                "mean": float(health_mean) if not pd.isna(health_mean) else 70,
                "median": float(df['health_score'].median()) if 'health_score' in df.columns and not df['health_score'].isna().all() else 70,
                "min": float(df['health_score'].min()) if 'health_score' in df.columns and not df['health_score'].isna().all() else 30,
                "max": float(df['health_score'].max()) if 'health_score' in df.columns and not df['health_score'].isna().all() else 100
            },
            "price_stats": {
                "mean_pkr": float(price_mean) if not pd.isna(price_mean) else 500,
                "median_pkr": float(df['price_pkr'].median()) if 'price_pkr' in df.columns and not df['price_pkr'].isna().all() else 500,
                "min_pkr": float(df['price_pkr'].min()) if 'price_pkr' in df.columns and not df['price_pkr'].isna().all() else 50,
                "max_pkr": float(df['price_pkr'].max()) if 'price_pkr' in df.columns and not df['price_pkr'].isna().all() else 2000
            },
            "missing_values": int(df.isnull().sum().sum()),
            "duplicates": int(df.duplicated().sum()),
            "last_loaded": datetime.now().isoformat()
        }
        
        return stats
    
    def save_processed_data(self, df: pd.DataFrame, filename: str = "cleaned_dataset.parquet"):
        """Save processed DataFrame to parquet"""
        file_path = self.processed_path / filename
        df.to_parquet(file_path, index=False)
        logger.info(f"Saved processed data to {file_path}")
    
    def clear_cache(self):
        """Clear the internal cache"""
        self._cache.clear()
        logger.info("Cache cleared")
    
    def get_item_image_path(self, item_id: str) -> Optional[Path]:
        """Get the image path for an item"""
        image_dir = self.data_path / "images" / "items"
        
        if not image_dir.exists():
            return None
        
        for category_dir in image_dir.iterdir():
            if category_dir.is_dir():
                img_path = category_dir / f"{item_id}.jpg"
                if img_path.exists():
                    return img_path
                
                img_path = category_dir / f"{item_id}.png"
                if img_path.exists():
                    return img_path
        
        return None
    
    def get_item_gif_path(self, item_id: str) -> Optional[Path]:
        """Get the GIF path for an item"""
        gif_dir = self.data_path / "gifs"
        
        if not gif_dir.exists():
            return None
        
        for subdir in gif_dir.iterdir():
            if subdir.is_dir():
                gif_path = subdir / f"{item_id}.gif"
                if gif_path.exists():
                    return gif_path
        
        return None
    
    def search_items(self, query: str, limit: int = 20) -> pd.DataFrame:
        """Search items by name or ingredients"""
        df = self.load_dataset()
        
        # Handle wildcard query
        if query == '*':
            return df.head(limit)
        
        # Search in item_name
        if 'item_name' in df.columns:
            name_mask = df['item_name'].str.contains(query, case=False, na=False)
        else:
            name_mask = pd.Series([False] * len(df))
        
        # Search in ingredients if column exists
        if 'ingredients_list' in df.columns:
            ing_mask = df['ingredients_list'].str.contains(query, case=False, na=False)
            mask = name_mask | ing_mask
        else:
            mask = name_mask
        
        results = df[mask].head(limit)
        
        # Add relevance score if results exist
        if len(results) > 0 and 'item_name' in results.columns:
            results = results.copy()
            results['relevance_score'] = results['item_name'].apply(
                lambda x: self._calculate_relevance(str(x), query) if pd.notna(x) else 0
            )
            results = results.sort_values('relevance_score', ascending=False)
        
        return results
    
    def _calculate_relevance(self, text: str, query: str) -> float:
        """Calculate simple relevance score for search"""
        if pd.isna(text):
            return 0.0
        
        text_lower = str(text).lower()
        query_lower = query.lower()
        
        if query_lower in text_lower:
            # Exact match gets higher score
            return 1.0 + (len(query_lower) / max(len(text_lower), 1))
        
        # Word match
        words = query_lower.split()
        matches = sum(1 for word in words if word in text_lower)
        
        return matches / len(words) if words else 0.0


# Convenience function for quick loading
def quick_load(sample_size: Optional[int] = None) -> pd.DataFrame:
    """Quick load function for rapid prototyping"""
    loader = DataLoader(use_cache=True)
    return loader.load_dataset(sample_size=sample_size)


if __name__ == "__main__":
    # Test the DataLoader
    loader = DataLoader()
    df = loader.load_dataset()
    print(f"Loaded {len(df)} rows")
    print(f"Columns: {df.columns.tolist()[:10]}...")
    
    stats = loader.get_statistics()
    print(f"\nStatistics: {json.dumps(stats, indent=2)}")