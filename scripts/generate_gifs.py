#!/usr/bin/env python3
"""
Generate animated GIFs for items
"""
import sys
sys.path.append('.')

import pandas as pd
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import imageio
from pathlib import Path
from tqdm import tqdm
from loguru import logger

def create_simple_pour_gif(item_name: str, output_path: Path):
    """Create a simple pouring animation"""
    frames = []
    for i in range(30):
        img = Image.new('RGB', (400, 400), color=(255, 255, 255))
        draw = ImageDraw.Draw(img)
        
        # Cup
        draw.rectangle([150, 200, 250, 350], outline='black', width=2)
        
        # Liquid level
        liquid_height = 200 + int((i / 30) * 150)
        draw.rectangle([152, liquid_height, 248, 348], fill=(139, 69, 19))
        
        # Text
        draw.text((100, 50), item_name[:20], fill='black')
        
        frames.append(np.array(img))
    
    imageio.mimsave(output_path, frames, duration=0.05, loop=0)

def main():
    logger.info("Generating GIFs...")
    
    # Load data
    from src.data.loader import DataLoader
    loader = DataLoader()
    df = loader.load_dataset(sample_size=100)
    
    gif_dir = Path("data/gifs/pouring")
    gif_dir.mkdir(parents=True, exist_ok=True)
    
    for _, row in tqdm(df.iterrows(), total=len(df)):
        item_id = row['item_id']
        item_name = row['item_name'][:30]
        output_path = gif_dir / f"{item_id}.gif"
        
        if not output_path.exists():
            create_simple_pour_gif(item_name, output_path)
    
    logger.info(f"Generated GIFs in {gif_dir}")

if __name__ == "__main__":
    main()