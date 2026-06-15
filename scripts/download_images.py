#!/usr/bin/env python3
"""
Download Images for Items
Fetches and saves images for all items in the dataset
"""
import sys
import os
from pathlib import Path
import requests
from tqdm import tqdm
from loguru import logger
import pandas as pd
import time

sys.path.append('.')

from src.data.loader import DataLoader

def download_image(url, save_path, timeout=10):
    """Download image from URL"""
    try:
        response = requests.get(url, timeout=timeout, stream=True)
        if response.status_code == 200:
            with open(save_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            return True
    except Exception as e:
        logger.debug(f"Failed to download {url}: {e}")
    return False

def main():
    logger.info("Starting image download...")
    
    # Create directories
    image_base = Path("data/images/items")
    categories = ['soup', 'tea', 'coffee', 'smoothie', 'juice', 'milkshake', 'detox_water']
    
    for cat in categories:
        (image_base / cat).mkdir(parents=True, exist_ok=True)
    
    # Load dataset
    loader = DataLoader()
    df = loader.load_dataset(sample_size=100)  # Limit for demo
    
    # Placeholder images (in production, you'd have real URLs)
    placeholder_url = "https://via.placeholder.com/300x200?text=NutriSip"
    
    for _, row in tqdm(df.iterrows(), total=len(df)):
        item_id = row['item_id']
        category = row['category'].lower()
        category_dir = image_base / category
        
        image_path = category_dir / f"{item_id}.jpg"
        
        # Check if image already exists
        if image_path.exists():
            continue
        
        # Get image URL (in real scenario, you'd have actual URLs)
        image_url = row.get('image_url', placeholder_url)
        
        if download_image(image_url, image_path):
            logger.debug(f"Downloaded image for {item_id}")
        else:
            # Create placeholder using PIL
            try:
                from PIL import Image, ImageDraw, ImageFont
                img = Image.new('RGB', (300, 200), color=(46, 204, 113))
                draw = ImageDraw.Draw(img)
                draw.text((100, 80), item_id[:15], fill='white')
                img.save(image_path)
                logger.debug(f"Created placeholder for {item_id}")
            except:
                pass
        
        # Be nice to servers
        time.sleep(0.1)
    
    logger.info(f"Images saved to {image_base}")

if __name__ == "__main__":
    main()