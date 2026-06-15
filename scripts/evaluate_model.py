#!/usr/bin/env python3
"""
Evaluate Trained Models
"""
import sys
import os
from pathlib import Path
import pickle
import json
import numpy as np
import pandas as pd
from datetime import datetime

sys.path.append('.')

from src.data.loader import DataLoader
from src.data.cleaner import DataCleaner
from src.data.splitter import DataSplitter
from src.models.hybrid_recommender import HybridRecommender
from loguru import logger

def main():
    logger.info("Starting model evaluation...")
    
    # Load data
    loader = DataLoader()
    df = loader.load_dataset(sample_size=5000)
    
    cleaner = DataCleaner(df)
    df = cleaner.clean()
    
    splitter = DataSplitter()
    _, _, test_df = splitter.train_val_test_split(df)
    
    # Load models
    logger.info("Loading models...")
    
    hybrid_model = HybridRecommender()
    hybrid_model.load_model("models/trained/hybrid_recommender.pkl")
    
    with open("models/trained/health_predictor.pkl", "rb") as f:
        health_predictor = pickle.load(f)
    with open("models/trained/feature_scaler.pkl", "rb") as f:
        scaler = pickle.load(f)
    
    # Evaluate hybrid recommender
    logger.info("Evaluating hybrid recommender...")
    precision_scores = []
    
    for _, row in test_df.head(100).iterrows():
        recs = hybrid_model.recommend(item_id=row['item_id'], top_k=5)
        if recs:
            # Simple precision: check if recommended items share same category
            same_category = sum(1 for r in recs if r[2] == row['category'])
            precision_scores.append(same_category / 5)
    
    avg_precision = np.mean(precision_scores) if precision_scores else 0
    logger.info(f"Average Precision@5: {avg_precision:.4f}")
    
    # Evaluate health predictor
    logger.info("Evaluating health predictor...")
    feature_cols = ['calories_per_serving', 'sugar_g_per_serving', 'protein_g', 
                    'caffeine_mg', 'price_pkr', 'preparation_time_minutes']
    available_cols = [c for c in feature_cols if c in test_df.columns]
    
    X_test = test_df[available_cols].fillna(0).values
    X_test_scaled = scaler.transform(X_test)
    y_test = test_df['health_score'].values
    
    y_pred = health_predictor.predict(X_test_scaled)
    mae = np.mean(np.abs(y_test - y_pred))
    rmse = np.sqrt(np.mean((y_test - y_pred) ** 2))
    
    logger.info(f"Health Predictor - MAE: {mae:.2f}, RMSE: {rmse:.2f}")
    
    # Save evaluation results
    results = {
        'timestamp': datetime.now().isoformat(),
        'test_size': len(test_df),
        'precision_at_5': float(avg_precision),
        'health_predictor_mae': float(mae),
        'health_predictor_rmse': float(rmse)
    }
    
    with open("models/trained/evaluation_results.json", "w") as f:
        json.dump(results, f, indent=2)
    
    logger.info(f"Evaluation results saved to models/trained/evaluation_results.json")
    logger.info("Evaluation complete!")

if __name__ == "__main__":
    main()