#!/usr/bin/env python3
"""
Deploy API Script
"""
import sys
import os
import subprocess
from pathlib import Path
from loguru import logger

def main():
    logger.info("Starting API deployment...")
    
    # Check if models exist
    model_dir = Path("models/trained")
    required_models = [
        "hybrid_recommender.pkl",
        "health_scorer.pkl",
        "allergy_filter.pkl"
    ]
    
    missing_models = [m for m in required_models if not (model_dir / m).exists()]
    
    if missing_models:
        logger.warning(f"Missing models: {missing_models}")
        logger.info("Running training first...")
        subprocess.run([sys.executable, "scripts/train_model.py"], check=True)
    
    # Check if dataset exists
    data_dir = Path("data/raw")
    if not (data_dir / "nutrisip_dataset_80k_rows_400_cols.csv").exists():
        logger.warning("Dataset not found. Generating...")
        subprocess.run([sys.executable, "scripts/generate_dataset.py"], check=True)
    
    # Start API server
    logger.info("Starting API server...")
    os.chdir(Path(__file__).parent.parent)
    subprocess.run([sys.executable, "-m", "uvicorn", "src.api.app:app", "--host", "0.0.0.0", "--port", "8000"])

if __name__ == "__main__":
    main()