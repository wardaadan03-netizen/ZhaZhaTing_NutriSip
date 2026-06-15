"""
Create feature_dataset.parquet from existing data
"""
import pandas as pd
import numpy as np
from pathlib import Path

def create_feature_dataset():
    """Create the feature dataset file"""
    
    # Try multiple possible locations
    possible_paths = [
        Path("data/processed/cleaned_dataset.parquet"),
        Path("data/raw/nutrisip_dataset_80k_rows_400_cols.csv"),
        Path("../data/processed/cleaned_dataset.parquet"),
        Path("../data/raw/nutrisip_dataset_80k_rows_400_cols.csv"),
    ]
    
    df = None
    
    for path in possible_paths:
        if path.exists():
            print(f"Found data at: {path}")
            if path.suffix == '.parquet':
                df = pd.read_parquet(path)
            else:
                df = pd.read_csv(path, low_memory=False)
            break
    
    if df is None:
        print("No existing data found. Generating sample dataset...")
        # Create sample dataset
        np.random.seed(42)
        n_samples = 10000
        
        df = pd.DataFrame({
            'item_id': [f'ITEM_{i:05d}' for i in range(n_samples)],
            'item_name': [f'Recipe_{i}' for i in range(n_samples)],
            'category': np.random.choice(['Soup', 'Tea', 'Coffee', 'Smoothie', 'Juice', 'Milkshake'], n_samples),
            'subcategory': np.random.choice(['Traditional', 'Modern', 'Fusion', 'Classic'], n_samples),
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
            'contains_soy': np.random.choice(['Yes', 'No'], n_samples),
            'contains_eggs': np.random.choice(['Yes', 'No'], n_samples),
            'flavor_notes': np.random.choice(['sweet, creamy', 'spicy, savory', 'fruity, fresh', 'earthy, rich', 'floral, light'], n_samples),
            'sweetness_level': np.random.randint(1, 10, n_samples),
            'spiciness_level': np.random.randint(1, 10, n_samples),
            'comfort_score': np.random.randint(1, 10, n_samples),
            'suitable_for_children': np.random.choice(['Yes', 'No', 'With caution'], n_samples),
            'suitable_for_seniors': np.random.choice(['Yes', 'No'], n_samples),
            'age_group_best': np.random.choice(['All Ages', 'Teens', 'Adults', 'Seniors', 'Children'], n_samples),
            'available_in_pakistan': np.random.choice(['Yes', 'No', 'Limited'], n_samples),
            'is_healthy_choice': np.random.choice(['Yes', 'No'], n_samples),
            'is_imaginary': False
        })
        print(f"Generated sample dataset: {df.shape}")
    
    # Clean the data
    print("Cleaning data...")
    
    # Replace infinite values
    df = df.replace([np.inf, -np.inf], np.nan)
    
    # Drop rows with missing essential columns
    essential_cols = ['item_id', 'item_name', 'category']
    df = df.dropna(subset=essential_cols)
    
    # Fill numeric columns with median
    numeric_cols = df.select_dtypes(include=[np.number]).columns
    for col in numeric_cols:
        df[col] = df[col].fillna(df[col].median())
    
    # Fill categorical columns with mode
    categorical_cols = df.select_dtypes(include=['object']).columns
    for col in categorical_cols:
        if df[col].isnull().any():
            mode_val = df[col].mode()
            if len(mode_val) > 0:
                df[col] = df[col].fillna(mode_val[0])
            else:
                df[col] = df[col].fillna('Unknown')
    
    # Create feature columns
    feature_cols = ['health_score', 'calories_per_serving', 'sugar_g_per_serving', 
                    'protein_g', 'caffeine_mg', 'price_pkr', 'preparation_time_minutes',
                    'sweetness_level', 'spiciness_level', 'comfort_score']
    
    # Ensure all feature columns exist
    for col in feature_cols:
        if col not in df.columns:
            df[col] = 0
    
    print(f"Final dataset shape: {df.shape}")
    print(f"Missing values: {df.isnull().sum().sum()}")
    
    # Save as parquet
    output_path = Path("data/processed/feature_dataset.parquet")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(output_path, index=False)
    
    print(f"\n✅ Feature dataset saved to: {output_path}")
    print(f"   Shape: {df.shape}")
    print(f"   Columns: {len(df.columns)}")
    
    return df

if __name__ == "__main__":
    df = create_feature_dataset()
    print("\n📊 Dataset Preview:")
    print(df[['item_id', 'item_name', 'category', 'health_score', 'price_pkr']].head())