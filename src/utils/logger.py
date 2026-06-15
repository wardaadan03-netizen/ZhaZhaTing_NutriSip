"""
Logging utility for NutriSip
"""
import logging
import sys
from pathlib import Path
from loguru import logger
import json
from datetime import datetime

class InterceptHandler(logging.Handler):
    """Intercept standard logging messages and redirect to loguru"""
    
    def emit(self, record):
        try:
            level = logger.level(record.levelname).name
        except ValueError:
            level = record.levelno
        
        frame, depth = logging.currentframe(), 2
        while frame.f_code.co_filename == logging.__file__:
            frame = frame.f_back
            depth += 1
        
        logger.opt(depth=depth, exception=record.exc_info).log(
            level, record.getMessage()
        )

def setup_logger(
    log_level: str = "INFO",
    log_file: str = "logs/app.log",
    rotation: str = "1 day",
    retention: str = "30 days",
    json_format: bool = False
):
    """
    Setup loguru logger
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR)
        log_file: Path to log file
        rotation: Log rotation interval
        retention: Log retention period
        json_format: Whether to output JSON format
    """
    # Remove default handler
    logger.remove()
    
    # Console handler
    if json_format:
        console_format = lambda record: json.dumps({
            "timestamp": record["time"].isoformat(),
            "level": record["level"].name,
            "module": record["name"],
            "message": record["message"]
        }) + "\n"
    else:
        console_format = (
            "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
            "<level>{level: <8}</level> | "
            "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
            "<level>{message}</level>"
        )
    
    logger.add(
        sys.stdout,
        format=console_format,
        level=log_level,
        colorize=True
    )
    
    # File handler
    log_path = Path(log_file)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    
    if json_format:
        file_format = lambda record: json.dumps({
            "timestamp": record["time"].isoformat(),
            "level": record["level"].name,
            "module": record["name"],
            "function": record["function"],
            "line": record["line"],
            "message": record["message"],
            "extra": record["extra"]
        }) + "\n"
    else:
        file_format = (
            "{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | "
            "{name}:{function}:{line} | {message}"
        )
    
    logger.add(
        log_path,
        format=file_format,
        level=log_level,
        rotation=rotation,
        retention=retention,
        compression="zip"
    )
    
    # Intercept standard logging
    logging.basicConfig(handlers=[InterceptHandler()], level=0)
    
    logger.info(f"Logger initialized. Log file: {log_file}")
    
    return logger

# Context manager for timing operations
class timing_logger:
    """Context manager for logging operation timing"""
    
    def __init__(self, operation_name: str):
        self.operation_name = operation_name
        self.start_time = None
    
    def __enter__(self):
        self.start_time = datetime.now()
        logger.info(f"Starting: {self.operation_name}")
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        duration = (datetime.now() - self.start_time).total_seconds()
        if exc_type:
            logger.error(f"Failed: {self.operation_name} after {duration:.2f}s")
        else:
            logger.info(f"Completed: {self.operation_name} in {duration:.2f}s")

# Function decorator for timing
def timed(func):
    """Decorator to log function execution time"""
    def wrapper(*args, **kwargs):
        start = datetime.now()
        result = func(*args, **kwargs)
        duration = (datetime.now() - start).total_seconds()
        logger.debug(f"{func.__name__} took {duration:.3f}s")
        return result
    return wrapper


if __name__ == "__main__":
    # Test logger
    logger = setup_logger(log_level="INFO", log_file="logs/test.log")
    logger.info("Test log message")
    logger.warning("Test warning")
    logger.error("Test error")
    print("Logger test complete!")