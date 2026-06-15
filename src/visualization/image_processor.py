"""
Image Processor Module - Handles image loading, resizing, and processing
"""
from PIL import Image, ImageOps, ImageFilter, ImageEnhance
from pathlib import Path
from typing import Optional, Tuple, List
import numpy as np
from loguru import logger

class ImageProcessor:
    """
    Process images for items (resize, crop, enhance, convert formats)
    """
    
    def __init__(self, image_dir: str = "data/images/"):
        """
        Initialize image processor
        
        Args:
            image_dir: Directory containing images
        """
        self.image_dir = Path(image_dir)
        self.thumb_dir = self.image_dir / "thumbnails"
        self.thumb_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"ImageProcessor initialized with dir: {image_dir}")
    
    def resize_image(self, 
                     image_path: Path, 
                     size: Tuple[int, int] = (200, 200),
                     maintain_aspect: bool = True) -> Optional[Image.Image]:
        """
        Resize an image
        
        Args:
            image_path: Path to image file
            size: Target size (width, height)
            maintain_aspect: Whether to maintain aspect ratio
            
        Returns:
            Resized PIL Image or None if error
        """
        try:
            img = Image.open(image_path)
            
            if maintain_aspect:
                img.thumbnail(size, Image.Resampling.LANCZOS)
                # Create blank canvas and center image
                new_img = Image.new('RGB', size, (255, 255, 255))
                new_img.paste(img, ((size[0] - img.width) // 2, (size[1] - img.height) // 2))
                return new_img
            else:
                return img.resize(size, Image.Resampling.LANCZOS)
        
        except Exception as e:
            logger.error(f"Failed to resize {image_path}: {e}")
            return None
    
    def create_thumbnail(self, 
                         image_path: Path, 
                         size: Tuple[int, int] = (100, 100)) -> Optional[Path]:
        """
        Create a thumbnail image
        
        Args:
            image_path: Path to original image
            size: Thumbnail size
            
        Returns:
            Path to thumbnail or None if error
        """
        try:
            thumbnail = self.resize_image(image_path, size, maintain_aspect=True)
            if thumbnail:
                thumb_path = self.thumb_dir / image_path.name
                thumbnail.save(thumb_path, 'JPEG', quality=85)
                return thumb_path
        except Exception as e:
            logger.error(f"Failed to create thumbnail for {image_path}: {e}")
        
        return None
    
    def enhance_image(self, 
                      image_path: Path,
                      brightness: float = 1.0,
                      contrast: float = 1.0,
                      sharpness: float = 1.0) -> Optional[Image.Image]:
        """
        Enhance image quality
        
        Args:
            image_path: Path to image
            brightness: Brightness factor (0-2)
            contrast: Contrast factor (0-2)
            sharpness: Sharpness factor (0-2)
            
        Returns:
            Enhanced PIL Image
        """
        try:
            img = Image.open(image_path)
            
            if brightness != 1.0:
                enhancer = ImageEnhance.Brightness(img)
                img = enhancer.enhance(brightness)
            
            if contrast != 1.0:
                enhancer = ImageEnhance.Contrast(img)
                img = enhancer.enhance(contrast)
            
            if sharpness != 1.0:
                enhancer = ImageEnhance.Sharpness(img)
                img = enhancer.enhance(sharpness)
            
            return img
        
        except Exception as e:
            logger.error(f"Failed to enhance {image_path}: {e}")
            return None
    
    def convert_to_rgb(self, image_path: Path) -> Optional[Image.Image]:
        """
        Convert image to RGB mode
        
        Args:
            image_path: Path to image
            
        Returns:
            RGB PIL Image
        """
        try:
            img = Image.open(image_path)
            if img.mode != 'RGB':
                img = img.convert('RGB')
            return img
        except Exception as e:
            logger.error(f"Failed to convert {image_path} to RGB: {e}")
            return None
    
    def get_image_colors(self, image_path: Path, n_colors: int = 5) -> List[Tuple[int, int, int]]:
        """
        Extract dominant colors from image
        
        Args:
            image_path: Path to image
            n_colors: Number of colors to extract
            
        Returns:
            List of RGB tuples
        """
        try:
            img = Image.open(image_path)
            img = img.resize((100, 100), Image.Resampling.LANCZOS)
            img_array = np.array(img).reshape(-1, 3)
            
            from sklearn.cluster import KMeans
            kmeans = KMeans(n_clusters=n_colors, random_state=42, n_init=10)
            kmeans.fit(img_array)
            
            colors = kmeans.cluster_centers_.astype(int)
            return [tuple(color) for color in colors]
        
        except Exception as e:
            logger.error(f"Failed to extract colors from {image_path}: {e}")
            return []
    
    def batch_create_thumbnails(self, df, image_column: str = 'image_url'):
        """
        Create thumbnails for all items in batch
        
        Args:
            df: DataFrame with image paths
            image_column: Column containing image paths
        """
        from tqdm import tqdm
        
        for _, row in tqdm(df.iterrows(), total=len(df)):
            image_path = row.get(image_column)
            if image_path and Path(image_path).exists():
                self.create_thumbnail(Path(image_path))
        
        logger.info(f"Batch created thumbnails")


if __name__ == "__main__":
    processor = ImageProcessor()
    print("ImageProcessor ready")