"""
Data Augmenter Module - Creates synthetic data variations
"""
import pandas as pd
import numpy as np
from typing import List, Dict, Optional, Tuple
import random
from loguru import logger

class DataAugmenter:
    """
    Creates augmented versions of existing data
    Useful for increasing dataset size and robustness
    """
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize augmenter
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or self._default_config()
        
    def _default_config(self) -> Dict:
        """Default configuration"""
        return {
            'noise_std': 0.05,
            'price_variation': 0.1,
            'calorie_variation': 0.1,
            'time_variation': 0.15,
            'max_augmentations_per_item': 5
        }
    
    def augment_numerical(self, df: pd.DataFrame, 
                          cols: List[str],
                          noise_std: float = None) -> pd.DataFrame:
        """
        Add Gaussian noise to numerical columns
        
        Args:
            df: Input DataFrame
            cols: Columns to augment
            noise_std: Standard deviation of noise
            
        Returns:
            Augmented DataFrame
        """
        df_aug = df.copy()
        noise_std = noise_std or self.config['noise_std']
        
        for col in cols:
            if col in df.columns:
                noise = np.random.normal(0, noise_std * df[col].std(), len(df))
                df_aug[col] = df[col] + noise
                df_aug[col] = df_aug[col].clip(lower=0)
        
        return df_aug
    
    def augment_price(self, df: pd.DataFrame, 
                      variation: float = None) -> pd.DataFrame:
        """
        Create price variations
        
        Args:
            df: Input DataFrame
            variation: Price variation percentage
            
        Returns:
            Augmented DataFrame
        """
        df_aug = df.copy()
        variation = variation or self.config['price_variation']
        
        if 'price_pkr' in df.columns:
            multiplier = 1 + np.random.uniform(-variation, variation, len(df))
            df_aug['price_pkr'] = (df['price_pkr'] * multiplier).round().astype(int)
            df_aug['price_pkr'] = df_aug['price_pkr'].clip(lower=10)
        
        return df_aug
    
    def augment_calories(self, df: pd.DataFrame,
                         variation: float = None) -> pd.DataFrame:
        """
        Create calorie variations
        
        Args:
            df: Input DataFrame
            variation: Calorie variation percentage
            
        Returns:
            Augmented DataFrame
        """
        df_aug = df.copy()
        variation = variation or self.config['calorie_variation']
        
        if 'calories_per_serving' in df.columns:
            multiplier = 1 + np.random.uniform(-variation, variation, len(df))
            df_aug['calories_per_serving'] = (df['calories_per_serving'] * multiplier).round().astype(int)
            df_aug['calories_per_serving'] = df_aug['calories_per_serving'].clip(lower=20)
        
        return df_aug
    
    def augment_prep_time(self, df: pd.DataFrame,
                          variation: float = None) -> pd.DataFrame:
        """
        Create preparation time variations
        
        Args:
            df: Input DataFrame
            variation: Time variation percentage
            
        Returns:
            Augmented DataFrame
        """
        df_aug = df.copy()
        variation = variation or self.config['time_variation']
        
        if 'preparation_time_minutes' in df.columns:
            multiplier = 1 + np.random.uniform(-variation, variation, len(df))
            df_aug['preparation_time_minutes'] = (df['preparation_time_minutes'] * multiplier).round().astype(int)
            df_aug['preparation_time_minutes'] = df_aug['preparation_time_minutes'].clip(lower=1, upper=180)
        
        return df_aug
    
    def create_synthetic_items(self, df: pd.DataFrame, 
                               n_synthetic: int) -> pd.DataFrame:
        """
        Create synthetic items by combining features from existing items
        
        Args:
            df: Input DataFrame
            n_synthetic: Number of synthetic items to create
            
        Returns:
            DataFrame with synthetic items
        """
        synthetic_items = []
        
        for _ in range(n_synthetic):
            # Sample two random items to blend
            item1 = df.sample(1).iloc[0]
            item2 = df.sample(1).iloc[0]
            
            synthetic = {}
            
            # Blend numerical features
            blend_ratio = random.random()
            for col in ['calories_per_serving', 'price_pkr', 'health_score', 
                       'sugar_g_per_serving', 'protein_g', 'preparation_time_minutes']:
                if col in df.columns:
                    synthetic[col] = int(item1[col] * blend_ratio + item2[col] * (1 - blend_ratio))
            
            # Combine names
            name_parts = [item1['item_name'].split()[0], item2['item_name'].split()[-1]]
            synthetic['item_name'] = f"Synthetic {' '.join(name_parts)}"
            
            # Random category
            synthetic['category'] = random.choice(df['category'].unique())
            
            # Combine ingredients
            if 'ingredients_list' in df.columns:
                ing1 = str(item1.get('ingredients_list', ''))
                ing2 = str(item2.get('ingredients_list', ''))
                synthetic['ingredients_list'] = f"{ing1[:50]} + {ing2[:50]}"
            
            # Health score (weighted average)
            synthetic['health_score'] = int(item1['health_score'] * blend_ratio + 
                                           item2['health_score'] * (1 - blend_ratio))
            
            # Price
            synthetic['price_pkr'] = int(synthetic['price_pkr'])
            
            # Country from one parent
            synthetic['country'] = item1['country'] if random.random() > 0.5 else item2['country']
            
            # Mark as synthetic
            synthetic['is_synthetic'] = True
            
            synthetic_items.append(synthetic)
        
        synthetic_df = pd.DataFrame(synthetic_items)
        logger.info(f"Created {len(synthetic_df)} synthetic items")
        
        return synthetic_df
    
    def augment_dataset(self, df: pd.DataFrame, 
                        augment_factor: int = 2) -> pd.DataFrame:
        """
        Apply multiple augmentations to increase dataset size
        
        Args:
            df: Input DataFrame
            augment_factor: How many times to augment
            
        Returns:
            Augmented DataFrame
        """
        augmented_dfs = [df]
        
        for i in range(augment_factor - 1):
            df_aug = df.copy()
            
            # Apply random augmentations
            if random.random() > 0.5:
                df_aug = self.augment_price(df_aug)
            if random.random() > 0.5:
                df_aug = self.augment_calories(df_aug)
            if random.random() > 0.5:
                df_aug = self.augment_prep_time(df_aug)
            
            # Add augmentation suffix
            df_aug['item_name'] = df_aug['item_name'] + f" (v{i+2})"
            df_aug['is_augmented'] = True
            
            augmented_dfs.append(df_aug)
        
        result = pd.concat(augmented_dfs, ignore_index=True)
        logger.info(f"Augmented dataset from {len(df)} to {len(result)} rows")
        
        return result


if __name__ == "__main__":
    from src.data.loader import DataLoader
    
    loader = DataLoader()
    df = loader.load_dataset(sample_size=100)
    
    augmenter = DataAugmenter()
    df_aug = augmenter.augment_dataset(df, augment_factor=3)
    
    print(f"Original: {len(df)}, Augmented: {len(df_aug)}")