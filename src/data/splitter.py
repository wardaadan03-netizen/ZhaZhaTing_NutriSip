"""
Data Splitter Module - Train/Test/Validation splitting with stratification
"""
import pandas as pd
import numpy as np
from typing import Tuple, Optional, List, Dict
from sklearn.model_selection import train_test_split, StratifiedKFold
from loguru import logger
from pathlib import Path

class DataSplitter:
    """
    Handles dataset splitting for training, validation, and testing
    Supports stratification, time-based splits, and cross-validation
    """
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize splitter
        
        Args:
            config: Configuration dictionary with split ratios
        """
        self.config = config or self._default_config()
        self.random_state = 42
        self.splits_history = []
        
    def _default_config(self) -> Dict:
        """Default split configuration"""
        return {
            'train_ratio': 0.7,
            'val_ratio': 0.15,
            'test_ratio': 0.15,
            'stratify_by': ['category', 'health_score_binned'],
            'min_samples_per_class': 5,
            'shuffle': True
        }
    
    def train_val_test_split(self, 
                             df: pd.DataFrame,
                             target_col: Optional[str] = None,
                             stratify: bool = True) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """
        Split data into train, validation, and test sets
        
        Args:
            df: Input DataFrame
            target_col: Column to stratify by (optional)
            stratify: Whether to use stratification
            
        Returns:
            Tuple of (train_df, val_df, test_df)
        """
        logger.info(f"Splitting {len(df)} rows into train/val/test...")
        
        # Make a copy to avoid modifying original
        df = df.copy()
        
        # Handle NaN values - drop rows with NaN in stratification columns
        if stratify:
            # Get columns for stratification
            strat_cols = []
            if target_col and target_col in df.columns:
                strat_cols.append(target_col)
            
            if 'category' in df.columns:
                strat_cols.append('category')
            
            if strat_cols:
                # Drop rows with NaN in stratification columns
                before_len = len(df)
                df = df.dropna(subset=strat_cols)
                after_len = len(df)
                if before_len > after_len:
                    logger.warning(f"Dropped {before_len - after_len} rows with NaN in {strat_cols}")
        
        # Also handle NaN in features for the split
        # For stratification, we need a clean series
        if stratify and target_col and target_col in df.columns:
            stratify_labels = df[target_col].fillna('unknown')
        elif stratify and 'category' in df.columns:
            stratify_labels = df['category'].fillna('unknown')
        else:
            stratify_labels = None
        
        # First split: train+val vs test
        train_val_size = self.config['train_ratio'] + self.config['val_ratio']
        test_size = self.config['test_ratio']
        
        try:
            train_val_df, test_df = train_test_split(
                df,
                test_size=test_size,
                random_state=self.random_state,
                shuffle=self.config['shuffle'],
                stratify=stratify_labels if stratify_labels is not None else None
            )
        except ValueError as e:
            logger.warning(f"Stratification failed: {e}. Falling back to non-stratified split.")
            train_val_df, test_df = train_test_split(
                df,
                test_size=test_size,
                random_state=self.random_state,
                shuffle=self.config['shuffle']
            )
        
        # Second split: train vs val
        train_ratio_adjusted = self.config['train_ratio'] / train_val_size
        
        # Prepare stratification for second split
        if stratify and stratify_labels is not None:
            stratify_labels_train_val = stratify_labels.loc[train_val_df.index]
        else:
            stratify_labels_train_val = None
        
        try:
            train_df, val_df = train_test_split(
                train_val_df,
                test_size=1 - train_ratio_adjusted,
                random_state=self.random_state,
                shuffle=self.config['shuffle'],
                stratify=stratify_labels_train_val
            )
        except ValueError as e:
            logger.warning(f"Second split stratification failed: {e}. Using non-stratified.")
            train_df, val_df = train_test_split(
                train_val_df,
                test_size=1 - train_ratio_adjusted,
                random_state=self.random_state,
                shuffle=self.config['shuffle']
            )
        
        # Log split sizes
        self._log_split_results(train_df, val_df, test_df)
        
        # Save split history
        self.splits_history.append({
            'train_size': len(train_df),
            'val_size': len(val_df),
            'test_size': len(test_df),
            'train_ratio': len(train_df) / len(df),
            'val_ratio': len(val_df) / len(df),
            'test_ratio': len(test_df) / len(df)
        })
        
        return train_df, val_df, test_df
    
    def _create_stratification_labels(self, df: pd.DataFrame) -> pd.Series:
        """Create stratification labels from multiple columns"""
        df_copy = df.copy()
        
        # Bin health scores if available
        if 'health_score' in df_copy.columns:
            df_copy['health_score_binned'] = pd.cut(
                df_copy['health_score'], 
                bins=[0, 30, 50, 70, 85, 101],
                labels=['very_low', 'low', 'medium', 'high', 'very_high']
            )
        else:
            df_copy['health_score_binned'] = 'unknown'
        
        # Combine category and health score bin for stratification
        if 'category' in df_copy.columns:
            stratify_labels = df_copy['category'].astype(str) + '_' + df_copy['health_score_binned'].astype(str)
        else:
            stratify_labels = df_copy['health_score_binned']
        
        # Check minimum samples per class
        value_counts = stratify_labels.value_counts()
        small_classes = value_counts[value_counts < self.config['min_samples_per_class']].index
        
        if len(small_classes) > 0:
            logger.warning(f"Classes with < {self.config['min_samples_per_class']} samples: {list(small_classes)}")
            # Combine small classes into 'other'
            stratify_labels = stratify_labels.apply(
                lambda x: 'other' if x in small_classes else x
            )
        
        return stratify_labels
    
    def _log_split_results(self, train_df: pd.DataFrame, val_df: pd.DataFrame, test_df: pd.DataFrame):
        """Log split results"""
        total = len(train_df) + len(val_df) + len(test_df)
        logger.info(f"Split results:")
        logger.info(f"  Train: {len(train_df)} rows ({len(train_df)/total*100:.1f}%)")
        logger.info(f"  Val:   {len(val_df)} rows ({len(val_df)/total*100:.1f}%)")
        logger.info(f"  Test:  {len(test_df)} rows ({len(test_df)/total*100:.1f}%)")
    
    def k_fold_split(self, 
                     df: pd.DataFrame, 
                     n_folds: int = 5,
                     shuffle: bool = True) -> List[Tuple[pd.DataFrame, pd.DataFrame]]:
        """
        Create K-Fold cross-validation splits
        
        Args:
            df: Input DataFrame
            n_folds: Number of folds
            shuffle: Whether to shuffle before splitting
            
        Returns:
            List of (train_df, val_df) tuples for each fold
        """
        logger.info(f"Creating {n_folds}-fold cross-validation splits...")
        
        # Handle NaN values
        df = df.dropna(subset=['category'] if 'category' in df.columns else None)
        
        # Create stratification labels
        stratify_labels = self._create_stratification_labels(df)
        
        skf = StratifiedKFold(n_splits=n_folds, shuffle=shuffle, random_state=self.random_state)
        
        folds = []
        for fold_idx, (train_idx, val_idx) in enumerate(skf.split(df, stratify_labels)):
            train_df = df.iloc[train_idx]
            val_df = df.iloc[val_idx]
            folds.append((train_df, val_df))
            logger.info(f"Fold {fold_idx + 1}: Train={len(train_df)}, Val={len(val_df)}")
        
        return folds
    
    def time_based_split(self, 
                         df: pd.DataFrame, 
                         date_col: str,
                         train_cutoff_date: str,
                         val_cutoff_date: str) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """
        Split data based on time (for temporal validation)
        
        Args:
            df: Input DataFrame with date column
            date_col: Name of date column
            train_cutoff_date: End date for training data
            val_cutoff_date: End date for validation data
            
        Returns:
            Tuple of (train_df, val_df, test_df)
        """
        logger.info(f"Performing time-based split...")
        
        # Convert to datetime if needed
        df = df.copy()
        df[date_col] = pd.to_datetime(df[date_col])
        
        train_df = df[df[date_col] <= train_cutoff_date]
        val_df = df[(df[date_col] > train_cutoff_date) & (df[date_col] <= val_cutoff_date)]
        test_df = df[df[date_col] > val_cutoff_date]
        
        logger.info(f"Time-based split results:")
        logger.info(f"  Train (<= {train_cutoff_date}): {len(train_df)} rows")
        logger.info(f"  Val ({train_cutoff_date} to {val_cutoff_date}): {len(val_df)} rows")
        logger.info(f"  Test (>{val_cutoff_date}): {len(test_df)} rows")
        
        return train_df, val_df, test_df
    
    def save_splits(self, 
                    train_df: pd.DataFrame, 
                    val_df: pd.DataFrame, 
                    test_df: pd.DataFrame,
                    output_dir: str = "data/processed/"):
        """Save split data to disk"""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        train_df.to_parquet(output_path / "train_data.parquet", index=False)
        val_df.to_parquet(output_path / "val_data.parquet", index=False)
        test_df.to_parquet(output_path / "test_data.parquet", index=False)
        
        logger.info(f"Saved splits to {output_dir}")
    
    def load_splits(self, input_dir: str = "data/processed/") -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """Load saved splits from disk"""
        input_path = Path(input_dir)
        
        train_df = pd.read_parquet(input_path / "train_data.parquet")
        val_df = pd.read_parquet(input_path / "val_data.parquet")
        test_df = pd.read_parquet(input_path / "test_data.parquet")
        
        logger.info(f"Loaded splits from {input_dir}")
        
        return train_df, val_df, test_df
    
    def get_split_summary(self) -> Dict:
        """Get summary of last split operation"""
        if not self.splits_history:
            return {"message": "No splits performed yet"}
        return self.splits_history[-1]


if __name__ == "__main__":
    # Test the splitter
    from src.data.loader import DataLoader
    
    loader = DataLoader()
    df = loader.load_dataset(sample_size=1000)
    
    splitter = DataSplitter()
    train, val, test = splitter.train_val_test_split(df)
    
    print(f"Train: {len(train)}, Val: {len(val)}, Test: {len(test)}")