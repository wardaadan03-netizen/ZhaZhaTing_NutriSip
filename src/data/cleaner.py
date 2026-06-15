"""
Complete Data Cleaner Module - Handles missing values, duplicates, typos, and outliers
"""
import pandas as pd
import numpy as np
from typing import List, Dict, Optional, Tuple
import re
from loguru import logger
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler

class DataCleaner:
    """
    Comprehensive data cleaning for NutriSip dataset
    Handles:
    - Missing values (strategic imputation)
    - Duplicate removal (intelligent)
    - Typo correction (regex patterns)
    - Outlier detection and handling
    - Data type correction
    """
    
    # Known typos and their corrections
    TYPO_CORRECTIONS = {
        # Country typos
        'Pakinstan': 'Pakistan',
        'Pakisan': 'Pakistan',
        'Pak': 'Pakistan',
        'Inda': 'India',
        'Indai': 'India',
        'Japn': 'Japan',
        'Japa': 'Japan',
        'Chian': 'China',
        'Tailand': 'Thailand',
        'Tailand': 'Thailand',
        'USa': 'USA',
        'U.S.A': 'USA',
        'Unitd States': 'USA',
        'Britan': 'UK',
        'Engalnd': 'UK',
        
        # Category typos
        'Souop': 'Soup',
        'Soupo': 'Soup',
        'Tee': 'Tea',
        'Taea': 'Tea',
        'Coffe': 'Coffee',
        'Coffea': 'Coffee',
        'Smoothi': 'Smoothie',
        'Smothie': 'Smoothie',
        'Juise': 'Juice',
        'Milkshkae': 'Milkshake',
        'Detocs': 'Detox Water',
        
        # Difficulty typos
        'Eassy': 'Easy',
        'Eazy': 'Easy',
        'Meduim': 'Medium',
        'Mediem': 'Medium',
        'Mediam': 'Medium',
        'Hrad': 'Hard',
        'Herd': 'Hard',
        'Legendery': 'Legendary'
    }
    
    def __init__(self, df: pd.DataFrame, config: Optional[Dict] = None):
        """
        Initialize cleaner
        
        Args:
            df: Input DataFrame
            config: Configuration dictionary for cleaning parameters
        """
        self.df = df.copy()
        self.config = config or self._default_config()
        self.cleaning_log = []
        
    def _default_config(self) -> Dict:
        """Default cleaning configuration"""
        return {
            'missing_threshold': 0.5,  # Drop columns with >50% missing
            'outlier_method': 'iqr',    # 'iqr' or 'zscore'
            'outlier_threshold': 3,      # Number of IQRs or z-score
            'fix_typos': True,
            'remove_duplicates': True,
            'fill_missing_numeric': 'median',
            'fill_missing_categorical': 'mode',
            'normalize_health_score': True
        }
    
    def clean(self, verbose: bool = True) -> pd.DataFrame:
        """
        Run complete cleaning pipeline
        
        Args:
            verbose: Whether to log progress
            
        Returns:
            Cleaned DataFrame
        """
        logger.info("Starting cleaning pipeline...")
        
        # Step 1: Fix data types
        self.df = self._fix_data_types()
        self._log("Fixed data types")
        
        # Step 2: Fix typos
        if self.config['fix_typos']:
            self.df = self._fix_typos()
            self._log("Fixed typos")
        
        # Step 3: Handle missing values
        self.df = self._handle_missing_values()
        self._log("Handled missing values")
        
        # Step 4: Remove duplicates
        if self.config['remove_duplicates']:
            self.df = self._remove_duplicates()
            self._log("Removed duplicates")
        
        # Step 5: Handle outliers
        self.df = self._handle_outliers()
        self._log("Handled outliers")
        
        # Step 6: Normalize health score
        if self.config['normalize_health_score'] and 'health_score' in self.df.columns:
            self.df = self._normalize_health_score()
            self._log("Normalized health scores")
        
        if verbose:
            self._print_summary()
        
        logger.info("Cleaning pipeline complete")
        return self.df
    
    def _fix_data_types(self) -> pd.DataFrame:
        """Convert columns to appropriate data types"""
        
        # Numeric columns that should be int/float
        numeric_cols = [
            'calories_per_serving', 'caffeine_mg', 'sugar_g_per_serving',
            'protein_g', 'preparation_time_minutes', 'health_score',
            'price_pkr', 'sweetness_level', 'spiciness_level',
            'comfort_score', 'suitable_for_children_score'
        ]
        
        for col in numeric_cols:
            if col in self.df.columns:
                self.df[col] = pd.to_numeric(self.df[col], errors='coerce')
        
        # Categorical columns
        categorical_cols = [
            'category', 'subcategory', 'cuisine_origin', 'country',
            'difficulty_level', 'contains_dairy', 'contains_nuts',
            'contains_gluten', 'is_healthy_choice', 'suitable_for_children',
            'suitable_for_seniors', 'available_in_pakistan'
        ]
        
        for col in categorical_cols:
            if col in self.df.columns:
                self.df[col] = self.df[col].astype(str)
        
        return self.df
    
    def _fix_typos(self) -> pd.DataFrame:
        """Fix common typos in text columns"""
        
        # Columns to check for typos
        text_cols = ['country', 'category', 'difficulty_level', 'cuisine_origin']
        
        for col in text_cols:
            if col in self.df.columns:
                self.df[col] = self.df[col].replace(self.TYPO_CORRECTIONS)
        
        return self.df
    
    def _handle_missing_values(self) -> pd.DataFrame:
        """Strategically handle missing values"""
        
        # Drop columns with too many missing values
        missing_percent = self.df.isnull().mean()
        cols_to_drop = missing_percent[missing_percent > self.config['missing_threshold']].index.tolist()
        
        if cols_to_drop:
            self.df = self.df.drop(columns=cols_to_drop)
            self._log(f"Dropped columns: {cols_to_drop}")
        
        # Fill numeric columns
        numeric_cols = self.df.select_dtypes(include=[np.number]).columns
        for col in numeric_cols:
            if self.df[col].isnull().any():
                if self.config['fill_missing_numeric'] == 'median':
                    self.df[col] = self.df[col].fillna(self.df[col].median())
                elif self.config['fill_missing_numeric'] == 'mean':
                    self.df[col] = self.df[col].fillna(self.df[col].mean())
                elif self.config['fill_missing_numeric'] == 'zero':
                    self.df[col] = self.df[col].fillna(0)
        
        # Fill categorical columns
        categorical_cols = self.df.select_dtypes(include=['object']).columns
        for col in categorical_cols:
            if self.df[col].isnull().any():
                if self.config['fill_missing_categorical'] == 'mode':
                    mode_value = self.df[col].mode()
                    if len(mode_value) > 0:
                        self.df[col] = self.df[col].fillna(mode_value[0])
                    else:
                        self.df[col] = self.df[col].fillna('Unknown')
                else:
                    self.df[col] = self.df[col].fillna('Unknown')
        
        return self.df
    
    def _remove_duplicates(self) -> pd.DataFrame:
        """Remove duplicate rows intelligently"""
        
        initial_len = len(self.df)
        
        # Define subset for duplicate detection (ignoring unique IDs)
        if 'item_id' in self.df.columns:
            duplicate_subset = [col for col in self.df.columns if col != 'item_id']
        else:
            duplicate_subset = None
        
        self.df = self.df.drop_duplicates(subset=duplicate_subset, keep='first')
        
        removed = initial_len - len(self.df)
        if removed > 0:
            self._log(f"Removed {removed} duplicate rows")
        
        return self.df
    
    def _handle_outliers(self) -> pd.DataFrame:
        """Detect and handle outliers in numerical columns"""
        
        outlier_cols = ['calories_per_serving', 'price_pkr', 'preparation_time_minutes']
        
        for col in outlier_cols:
            if col in self.df.columns:
                if self.config['outlier_method'] == 'iqr':
                    Q1 = self.df[col].quantile(0.25)
                    Q3 = self.df[col].quantile(0.75)
                    IQR = Q3 - Q1
                    lower_bound = Q1 - self.config['outlier_threshold'] * IQR
                    upper_bound = Q3 + self.config['outlier_threshold'] * IQR
                    
                    outliers = self.df[(self.df[col] < lower_bound) | (self.df[col] > upper_bound)]
                    
                    if len(outliers) > 0:
                        # Cap outliers instead of removing
                        self.df[col] = self.df[col].clip(lower_bound, upper_bound)
                        self._log(f"Capped {len(outliers)} outliers in {col}")
                
                elif self.config['outlier_method'] == 'zscore':
                    z_scores = np.abs((self.df[col] - self.df[col].mean()) / self.df[col].std())
                    outliers = self.df[z_scores > self.config['outlier_threshold']]
                    
                    if len(outliers) > 0:
                        # Cap to 3 standard deviations
                        upper_limit = self.df[col].mean() + self.config['outlier_threshold'] * self.df[col].std()
                        lower_limit = self.df[col].mean() - self.config['outlier_threshold'] * self.df[col].std()
                        self.df[col] = self.df[col].clip(lower_limit, upper_limit)
                        self._log(f"Capped {len(outliers)} outliers in {col}")
        
        return self.df
    
    def _normalize_health_score(self) -> pd.DataFrame:
        """Normalize health scores to 0-100 range"""
        
        if 'health_score' in self.df.columns:
            min_score = self.df['health_score'].min()
            max_score = self.df['health_score'].max()
            
            if max_score > min_score:
                self.df['health_score_normalized'] = (
                    (self.df['health_score'] - min_score) / (max_score - min_score) * 100
                )
            else:
                self.df['health_score_normalized'] = self.df['health_score']
        
        return self.df
    
    def _log(self, message: str):
        """Add message to cleaning log"""
        self.cleaning_log.append(message)
        logger.debug(message)
    
    def _print_summary(self):
        """Print cleaning summary"""
        print("\n" + "="*50)
        print("CLEANING SUMMARY")
        print("="*50)
        print(f"Final shape: {self.df.shape}")
        print(f"Missing values remaining: {self.df.isnull().sum().sum()}")
        print(f"Cleaning steps: {len(self.cleaning_log)}")
        print("\nColumns:")
        for col in self.df.columns[:20]:
            print(f"  - {col}: {self.df[col].dtype}")
        if len(self.df.columns) > 20:
            print(f"  ... and {len(self.df.columns) - 20} more")
    
    def get_cleaning_report(self) -> Dict:
        """Get detailed cleaning report"""
        return {
            'initial_shape': None,  # Would need to store initial
            'final_shape': self.df.shape,
            'missing_values_before': None,
            'missing_values_after': self.df.isnull().sum().sum(),
            'cleaning_steps': self.cleaning_log,
            'data_types': self.df.dtypes.astype(str).to_dict(),
            'memory_usage': f"{self.df.memory_usage(deep=True).sum() / 1024**2:.2f} MB"
        }
    
    def validate(self) -> Tuple[bool, List[str]]:
        """Validate cleaned data quality"""
        is_valid = True
        issues = []
        
        # Check for required columns
        required_cols = ['item_name', 'category']
        for col in required_cols:
            if col not in self.df.columns:
                is_valid = False
                issues.append(f"Missing required column: {col}")
        
        # Check for missing values
        if self.df.isnull().sum().sum() > 0:
            is_valid = False
            issues.append(f"Still has {self.df.isnull().sum().sum()} missing values")
        
        # Check for negative values in numeric columns that should be positive
        numeric_cols = ['calories_per_serving', 'price_pkr']
        for col in numeric_cols:
            if col in self.df.columns and (self.df[col] < 0).any():
                is_valid = False
                issues.append(f"Negative values found in {col}")
        
        return is_valid, issues


# Function to create default external files
def create_default_external_files(data_path: str = "data/external/"):
    """Create default external mapping files"""
    import os
    os.makedirs(data_path, exist_ok=True)
    
    # Allergy substitutes
    allergy_df = pd.DataFrame({
        'allergen': ['dairy', 'dairy', 'dairy', 'nuts', 'nuts', 'gluten', 'eggs', 'soy'],
        'original_ingredient': ['milk', 'cream', 'butter', 'almonds', 'walnuts', 'wheat flour', 'eggs', 'soy sauce'],
        'substitute_ingredient': ['oat milk', 'coconut cream', 'vegan butter', 'sunflower seeds', 'pumpkin seeds', 'rice flour', 'flax egg', 'coconut aminos'],
        'substitution_ratio': ['1:1', '1:1', '1:1', '1:1', '1:1', '1:1', '1 egg=1 tbsp flax+3 tbsp water', '1:1'],
        'notes': ['Use unsweetened', 'Adds coconut flavor', 'Available at most stores', 'Toast for flavor', 'Raw or toasted', 'Add xanthan gum', 'Let sit 15 min', 'Lower sodium option']
    })
    allergy_df.to_csv(os.path.join(data_path, 'allergy_substitutes.csv'), index=False)
    
    # Age group mapping
    age_df = pd.DataFrame({
        'age_group': ['infant_0_1', 'toddler_1_3', 'child_4_8', 'preteen_9_12', 'teen_13_17', 
                     'young_adult_18_25', 'adult_26_40', 'middle_age_41_60', 'senior_60_plus'],
        'min_age': [0, 1, 4, 9, 13, 18, 26, 41, 60],
        'max_age': [1, 3, 8, 12, 17, 25, 40, 60, 120],
        'caffeine_limit_mg': [0, 0, 50, 100, 150, 300, 400, 400, 300],
        'sugar_limit_g': [0, 10, 15, 20, 25, 35, 35, 30, 25]
    })
    age_df.to_csv(os.path.join(data_path, 'age_group_mapping.csv'), index=False)
    
    print(f"Created external files in {data_path}")


if __name__ == "__main__":
    # Test the cleaner
    from src.data.loader import DataLoader
    
    loader = DataLoader()
    df = loader.load_dataset()
    
    cleaner = DataCleaner(df)
    cleaned_df = cleaner.clean()
    
    is_valid, issues = cleaner.validate()
    print(f"\nValidation: {'PASSED' if is_valid else 'FAILED'}")
    if issues:
        print(f"Issues: {issues}")