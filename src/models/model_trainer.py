"""
Model Trainer - Orchestrates training of all models
"""
import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
from loguru import logger
import pickle
import json

from src.data.loader import DataLoader
from src.data.cleaner import DataCleaner
from src.data.splitter import DataSplitter
from src.features.feature_engineer import FeatureEngineer
from src.models.content_based import ContentBasedRecommender
from src.models.collaborative_filtering import CollaborativeFiltering
from src.models.hybrid_recommender import HybridRecommender
from src.models.allergy_filter import AllergyFilter
from src.models.health_scorer import HealthScorer

class ModelTrainer:
    """Orchestrates the training pipeline"""
    
    def __init__(self, config: dict = None):
        self.config = config or {}
        self.models_dir = Path("models/trained")
        self.models_dir.mkdir(parents=True, exist_ok=True)
        
    def run_full_pipeline(self, sample_size: int = None):
        """Run complete training pipeline"""
        logger.info("="*60)
        logger.info("Starting Model Training Pipeline")
        logger.info("="*60)
        
        # 1. Load data
        logger.info("Step 1: Loading data...")
        loader = DataLoader()
        df = loader.load_dataset(sample_size=sample_size)
        
        # 2. Clean data
        logger.info("Step 2: Cleaning data...")
        cleaner = DataCleaner(df)
        df = cleaner.clean()
        
        # 3. Split data
        logger.info("Step 3: Splitting data...")
        splitter = DataSplitter()
        train_df, val_df, test_df = splitter.train_val_test_split(df)
        
        # 4. Feature engineering
        logger.info("Step 4: Feature engineering...")
        feature_engineer = FeatureEngineer()
        train_features = feature_engineer.create_features(train_df, fit=True)
        feature_engineer.save(self.models_dir / "feature_engineer.pkl")
        
        # 5. Train content-based model
        logger.info("Step 5: Training content-based model...")
        content_model = ContentBasedRecommender()
        content_model.fit(train_df)
        content_model.save(self.models_dir / "content_based.pkl")
        
        # 6. Train health scorer
        logger.info("Step 6: Training health scorer...")
        health_scorer = HealthScorer()
        train_df = health_scorer.score_dataframe(train_df)
        with open(self.models_dir / "health_scorer.pkl", 'wb') as f:
            pickle.dump(health_scorer, f)
        
        # 7. Train allergy filter
        logger.info("Step 7: Training allergy filter...")
        allergy_filter = AllergyFilter()
        allergy_filter.fit(train_df)
        allergy_filter.save(self.models_dir / "allergy_filter.pkl")
        
        # 8. Train hybrid recommender
        logger.info("Step 8: Training hybrid recommender...")
        hybrid_model = HybridRecommender()
        hybrid_model.fit(train_df)
        hybrid_model.save_model(self.models_dir / "hybrid_recommender.pkl")
        
        # 9. Evaluate
        logger.info("Step 9: Evaluating models...")
        eval_results = self._evaluate(hybrid_model, test_df)
        
        # 10. Save results
        with open(self.models_dir / "training_results.json", 'w') as f:
            json.dump(eval_results, f, indent=2)
        
        logger.info("="*60)
        logger.info("Training Complete!")
        logger.info(f"Models saved to: {self.models_dir}")
        logger.info(f"Evaluation: {eval_results}")
        
        return eval_results
    
    def _evaluate(self, model, test_df):
        """Evaluate model on test data"""
        results = {
            'timestamp': datetime.now().isoformat(),
            'test_size': len(test_df),
            'sample_recommendations': []
        }
        
        # Test on random items
        sample_items = test_df.sample(min(10, len(test_df)))['item_id'].tolist()
        
        for item_id in sample_items:
            recs = model.recommend(item_id, top_k=5)
            results['sample_recommendations'].append({
                'item_id': item_id,
                'recommendations': [r[0] for r in recs],
                'scores': [float(r[1]) for r in recs]
            })
        
        return results


if __name__ == "__main__":
    trainer = ModelTrainer()
    trainer.run_full_pipeline(sample_size=5000)