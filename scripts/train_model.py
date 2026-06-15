#!/usr/bin/env python3
"""
Train All Models for NutriSip
"""
import sys
import os
from pathlib import Path
import pickle
import json
from datetime import datetime

sys.path.append('.')

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.metrics import mean_squared_error, accuracy_score
from loguru import logger

from src.data.loader import DataLoader
from src.data.cleaner import DataCleaner
from src.data.splitter import DataSplitter
from src.models.content_based import ContentBasedRecommender
from src.models.hybrid_recommender import HybridRecommender
from src.models.health_scorer import HealthScorer
from src.models.allergy_filter import AllergyFilter

def setup_logging():
    """Setup logging"""
    logger.remove()
    logger.add(sys.stdout, level="INFO")
    Path("logs").mkdir(exist_ok=True)
    logger.add("logs/training.log", rotation="1 day")

def main():
    setup_logging()
    logger.info("="*60)
    logger.info("Starting Model Training")
    logger.info("="*60)
    
    # Create directories
    Path("models/trained").mkdir(parents=True, exist_ok=True)
    
    # Load data
    logger.info("Loading data...")
    loader = DataLoader()
    df = loader.load_dataset(sample_size=10000)
    
    # Clean data
    logger.info("Cleaning data...")
    cleaner = DataCleaner(df)
    df = cleaner.clean()
    
    # Split data
    logger.info("Splitting data...")
    splitter = DataSplitter()
    train_df, val_df, test_df = splitter.train_val_test_split(df)
    
    # 1. Train Content-Based Recommender
    logger.info("Training Content-Based Recommender...")
    content_model = ContentBasedRecommender()
    content_model.fit(train_df)
    content_model.save("models/trained/content_based.pkl")
    
    # 2. Train Health Scorer
    logger.info("Training Health Scorer...")
    health_scorer = HealthScorer()
    train_df = health_scorer.score_dataframe(train_df)
    with open("models/trained/health_scorer.pkl", "wb") as f:
        pickle.dump(health_scorer, f)
    
    # 3. Train Allergy Filter
    logger.info("Training Allergy Filter...")
    allergy_filter = AllergyFilter()
    allergy_filter.fit(train_df)
    allergy_filter.save("models/trained/allergy_filter.pkl")
    
    # 4. Train Hybrid Recommender
    logger.info("Training Hybrid Recommender...")
    hybrid_model = HybridRecommender()
    hybrid_model.fit(train_df)
    hybrid_model.save_model("models/trained/hybrid_recommender.pkl")
    
    # 5. Train Health Predictor (Regression)
    logger.info("Training Health Predictor...")
    feature_cols = ['calories_per_serving', 'sugar_g_per_serving', 'protein_g', 
                    'caffeine_mg', 'price_pkr', 'preparation_time_minutes']
    available_cols = [c for c in feature_cols if c in train_df.columns]
    
    X_train = train_df[available_cols].fillna(0).values
    y_train = train_df['health_score'].values
    
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    
    rf_reg = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
    rf_reg.fit(X_train_scaled, y_train)
    
    # Save regressor
    with open("models/trained/health_predictor.pkl", "wb") as f:
        pickle.dump(rf_reg, f)
    with open("models/trained/feature_scaler.pkl", "wb") as f:
        pickle.dump(scaler, f)
    
    # 6. Train Category Classifier
    logger.info("Training Category Classifier...")
    le = LabelEncoder()
    y_cat = le.fit_transform(train_df['category'])
    
    rf_clf = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=-1)
    rf_clf.fit(X_train_scaled, y_cat)
    
    with open("models/trained/category_classifier.pkl", "wb") as f:
        pickle.dump(rf_clf, f)
    with open("models/trained/category_encoder.pkl", "wb") as f:
        pickle.dump(le, f)
    
    # Evaluate
    logger.info("Evaluating models...")
    
    # Test predictions
    X_test = test_df[available_cols].fillna(0).values
    X_test_scaled = scaler.transform(X_test)
    y_test = test_df['health_score'].values
    
    y_pred = rf_reg.predict(X_test_scaled)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    logger.info(f"Health Predictor RMSE: {rmse:.2f}")
    
    # Category accuracy
    y_cat_test = le.transform(test_df['category'])
    y_cat_pred = rf_clf.predict(X_test_scaled)
    acc = accuracy_score(y_cat_test, y_cat_pred)
    logger.info(f"Category Classifier Accuracy: {acc:.4f}")
    
    # Save results
    results = {
        'timestamp': datetime.now().isoformat(),
        'train_size': len(train_df),
        'val_size': len(val_df),
        'test_size': len(test_df),
        'health_predictor_rmse': float(rmse),
        'category_accuracy': float(acc),
        'models': ['content_based', 'hybrid_recommender', 'health_scorer', 'allergy_filter', 'health_predictor', 'category_classifier']
    }
    
    with open("models/trained/training_results.json", "w") as f:
        json.dump(results, f, indent=2)
    
    logger.info("="*60)
    logger.info("Training Complete!")
    logger.info(f"Models saved to models/trained/")
    logger.info(f"Results: {results}")

if __name__ == "__main__":
    main()