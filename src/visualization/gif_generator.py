"""
GIF Generator Module - Creates animated GIFs for items
"""
import imageio
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
from typing import Optional, List
import random
from loguru import logger

class GIFGenerator:
    """
    Generates animated GIFs for beverage and soup items
    Different animations for different categories
    """
    
    def __init__(self, output_dir: str = "data/gifs/"):
        """
        Initialize GIF generator
        
        Args:
            output_dir: Directory to save generated GIFs
        """
        self.output_dir = Path(output_dir)
        self.subdirs = ['pouring', 'stirring', 'blending', 'steaming']
        
        # Create subdirectories
        for subdir in self.subdirs:
            (self.output_dir / subdir).mkdir(parents=True, exist_ok=True)
        
        logger.info(f"GIFGenerator initialized with output dir: {output_dir}")
    
    def generate_pouring_gif(self, item_name: str, item_id: str, duration: float = 0.05):
        """
        Create a pouring animation GIF (for tea, coffee, drinks)
        
        Args:
            item_name: Name of the item
            item_id: Unique identifier for filename
            duration: Time per frame in seconds
        """
        frames = []
        width, height = 400, 400
        
        for i in range(30):  # 30 frames
            img = Image.new('RGB', (width, height), color=(255, 255, 255))
            draw = ImageDraw.Draw(img)
            
            # Draw cup/mug
            cup_x, cup_y = 150, 200
            cup_w, cup_h = 100, 150
            draw.rectangle([cup_x, cup_y, cup_x + cup_w, cup_y + cup_h], 
                          outline='black', width=2, fill=(240, 240, 240))
            
            # Draw handle
            draw.ellipse([cup_x + cup_w, cup_y + 50, cup_x + cup_w + 25, cup_y + 100], 
                        outline='black', width=2)
            
            # Liquid level (increases with frame)
            liquid_height = cup_y + cup_h - int((i / 30) * cup_h)
            draw.rectangle([cup_x + 2, liquid_height, cup_x + cup_w - 2, cup_y + cup_h - 2], 
                          fill=(139, 69, 19))
            
            # Pouring stream
            pour_start_y = max(50, 100 - i * 3)
            draw.line([(cup_x + cup_w//2, pour_start_y), 
                      (cup_x + cup_w//2, cup_y)], fill=(139, 69, 19), width=4)
            
            # Steam (optional)
            if i > 15:
                draw.ellipse([cup_x + 30, cup_y - 20, cup_x + 50, cup_y], 
                            fill=(200, 200, 200, 100))
            
            # Add text
            try:
                font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
            except:
                font = ImageFont.load_default()
            
            draw.text((50, 20), item_name[:25], fill='black', font=font)
            
            frames.append(np.array(img))
        
        # Save GIF
        output_path = self.output_dir / "pouring" / f"{item_id}.gif"
        imageio.mimsave(output_path, frames, duration=duration, loop=0)
        logger.debug(f"Generated pouring GIF: {output_path}")
        return str(output_path)
    
    def generate_stirring_gif(self, item_name: str, item_id: str, duration: float = 0.08):
        """
        Create a stirring animation GIF (for soups)
        
        Args:
            item_name: Name of the item
            item_id: Unique identifier for filename
            duration: Time per frame in seconds
        """
        frames = []
        width, height = 400, 400
        
        for angle in range(0, 360, 15):
            img = Image.new('RGB', (width, height), color=(255, 255, 255))
            draw = ImageDraw.Draw(img)
            
            # Draw bowl
            bowl_center = (200, 280)
            bowl_radius = 100
            draw.ellipse([bowl_center[0] - bowl_radius, bowl_center[1] - bowl_radius//2,
                         bowl_center[0] + bowl_radius, bowl_center[1] + bowl_radius//2],
                        outline='black', width=2, fill=(255, 245, 235))
            
            # Soup liquid
            draw.ellipse([bowl_center[0] - bowl_radius + 5, bowl_center[1] - bowl_radius//2 + 10,
                         bowl_center[0] + bowl_radius - 5, bowl_center[1] + bowl_radius//2 - 5],
                        fill=(255, 200, 100))
            
            # Spoon at rotating angle
            import math
            rad = math.radians(angle)
            spoon_x = bowl_center[0] + 50 * math.cos(rad)
            spoon_y = bowl_center[1] + 30 * math.sin(rad)
            draw.line([(bowl_center[0], bowl_center[1]), (spoon_x, spoon_y)], 
                     fill='gray', width=4)
            draw.ellipse([spoon_x - 6, spoon_y - 4, spoon_x + 6, spoon_y + 4], 
                        fill='gray')
            
            # Text
            try:
                font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
            except:
                font = ImageFont.load_default()
            
            draw.text((50, 20), item_name[:25], fill='black', font=font)
            
            frames.append(np.array(img))
        
        output_path = self.output_dir / "stirring" / f"{item_id}.gif"
        imageio.mimsave(output_path, frames, duration=duration, loop=0)
        logger.debug(f"Generated stirring GIF: {output_path}")
        return str(output_path)
    
    def generate_blending_gif(self, item_name: str, item_id: str, duration: float = 0.1):
        """
        Create a blending animation GIF (for smoothies, juices)
        
        Args:
            item_name: Name of the item
            item_id: Unique identifier for filename
            duration: Time per frame in seconds
        """
        frames = []
        width, height = 400, 400
        
        for i in range(20):
            img = Image.new('RGB', (width, height), color=(255, 255, 255))
            draw = ImageDraw.Draw(img)
            
            # Draw blender container
            draw.rectangle([150, 150, 250, 300], outline='black', width=2, fill=(200, 230, 255))
            
            # Liquid (blended color varies)
            colors = [(255, 100, 100), (255, 150, 50), (100, 255, 100), (150, 100, 255)]
            current_color = colors[i % len(colors)]
            draw.rectangle([152, 200, 248, 298], fill=current_color)
            
            # Blender base
            draw.rectangle([140, 300, 260, 320], fill='gray')
            
            # Splatter effect (random)
            if i > 5:
                for _ in range(random.randint(3, 8)):
                    x = random.randint(160, 240)
                    y = random.randint(170, 190)
                    draw.ellipse([x-3, y-3, x+3, y+3], fill=current_color)
            
            # Text
            try:
                font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
            except:
                font = ImageFont.load_default()
            
            draw.text((50, 20), item_name[:25], fill='black', font=font)
            
            frames.append(np.array(img))
        
        output_path = self.output_dir / "blending" / f"{item_id}.gif"
        imageio.mimsave(output_path, frames, duration=duration, loop=0)
        logger.debug(f"Generated blending GIF: {output_path}")
        return str(output_path)
    
    def generate_steaming_gif(self, item_name: str, item_id: str, duration: float = 0.05):
        """
        Create a steaming animation GIF (for hot soups, teas, coffees)
        
        Args:
            item_name: Name of the item
            item_id: Unique identifier for filename
            duration: Time per frame in seconds
        """
        frames = []
        width, height = 400, 400
        
        for i in range(25):
            img = Image.new('RGB', (width, height), color=(255, 255, 255))
            draw = ImageDraw.Draw(img)
            
            # Draw cup
            draw.rectangle([150, 200, 250, 350], outline='black', width=2, fill=(240, 240, 240))
            
            # Liquid
            draw.rectangle([152, 210, 248, 348], fill=(101, 67, 33))
            
            # Steam waves (animated)
            for s in range(3):
                offset = (i * 5 + s * 30) % 60
                steam_x = 170 + s * 30
                steam_y = 170 - offset
                if steam_y > 150:
                    draw.ellipse([steam_x - 10, steam_y - 10, steam_x + 10, steam_y + 10], 
                                fill=(200, 200, 200, 100))
            
            # Text
            try:
                font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
            except:
                font = ImageFont.load_default()
            
            draw.text((50, 20), item_name[:25], fill='black', font=font)
            
            frames.append(np.array(img))
        
        output_path = self.output_dir / "steaming" / f"{item_id}.gif"
        imageio.mimsave(output_path, frames, duration=duration, loop=0)
        logger.debug(f"Generated steaming GIF: {output_path}")
        return str(output_path)
    
    def generate_for_item(self, item_name: str, item_id: str, category: str):
        """
        Generate appropriate GIF based on category
        
        Args:
            item_name: Name of the item
            item_id: Unique identifier
            category: Category of the item (Soup, Tea, Coffee, Smoothie, etc.)
        """
        category = category.lower()
        
        if 'soup' in category:
            return self.generate_stirring_gif(item_name, item_id)
        elif 'tea' in category or 'coffee' in category:
            return self.generate_pouring_gif(item_name, item_id)
        elif 'smoothie' in category or 'juice' in category:
            return self.generate_blending_gif(item_name, item_id)
        else:
            return self.generate_steaming_gif(item_name, item_id)
    
    def batch_generate(self, df, limit: Optional[int] = None):
        """
        Generate GIFs for multiple items in batch
        
        Args:
            df: DataFrame with item data
            limit: Maximum number of items to process
        """
        from tqdm import tqdm
        
        items_to_process = df.head(limit) if limit else df
        
        for _, row in tqdm(items_to_process.iterrows(), total=len(items_to_process)):
            item_id = row.get('item_id', str(row.name))
            item_name = row.get('item_name', 'Item')
            category = row.get('category', 'Soup')
            
            # Check if GIF already exists
            gif_path = self.output_dir / "pouring" / f"{item_id}.gif"
            if not gif_path.exists():
                self.generate_for_item(item_name, item_id, category)
        
        logger.info(f"Batch generated GIFs for {len(items_to_process)} items")


if __name__ == "__main__":
    # Test GIF generation
    generator = GIFGenerator()
    generator.generate_pouring_gif("Test Tea", "TEST001")
    generator.generate_stirring_gif("Test Soup", "TEST002")
    generator.generate_blending_gif("Test Smoothie", "TEST003")
    print("Test GIFs generated in data/gifs/")