"""
Configuration management for NutriSip
"""
import os
import yaml
from pathlib import Path
from typing import Dict, Any, Optional
from dotenv import load_dotenv
from loguru import logger

# Load environment variables
load_dotenv()

class Config:
    """Configuration manager"""
    
    _instance = None
    _config = {}
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not self._config:
            self.load_config()
    
    def load_config(self, config_path: str = "config/config.yaml"):
        """Load configuration from YAML file"""
        config_file = Path(config_path)
        
        if config_file.exists():
            with open(config_file, 'r') as f:
                self._config = yaml.safe_load(f)
            logger.info(f"Loaded config from {config_path}")
        else:
            logger.warning(f"Config file not found: {config_path}, using defaults")
            self._config = self._default_config()
        
        # Override with environment variables
        self._override_from_env()
    
    def _default_config(self) -> Dict:
        """Default configuration"""
        return {
            'app': {
                'name': 'NutriSip',
                'version': '1.0.0',
                'environment': 'development',
                'debug': True
            },
            'api': {
                'host': '0.0.0.0',
                'port': 8000,
                'workers': 4,
                'rate_limit': 100
            },
            'data': {
                'raw_path': 'data/raw/',
                'processed_path': 'data/processed/',
                'external_path': 'data/external/'
            },
            'logging': {
                'level': 'INFO',
                'file': 'logs/app.log',
                'rotation': '1 day',
                'retention': '30 days'
            }
        }
    
    def _override_from_env(self):
        """Override config with environment variables"""
        # App settings
        if os.getenv('APP_ENV'):
            self._config['app']['environment'] = os.getenv('APP_ENV')
        if os.getenv('DEBUG', '').lower() == 'true':
            self._config['app']['debug'] = True
        
        # API settings
        if os.getenv('API_HOST'):
            self._config['api']['host'] = os.getenv('API_HOST')
        if os.getenv('API_PORT'):
            self._config['api']['port'] = int(os.getenv('API_PORT'))
        
        # Logging
        if os.getenv('LOG_LEVEL'):
            self._config['logging']['level'] = os.getenv('LOG_LEVEL')
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value by dot-separated key"""
        keys = key.split('.')
        value = self._config
        
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
            else:
                return default
        
        return value if value is not None else default
    
    def set(self, key: str, value: Any):
        """Set configuration value"""
        keys = key.split('.')
        config = self._config
        
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value
    
    @property
    def all(self) -> Dict:
        """Get all configuration"""
        return self._config.copy()
    
    def save(self, config_path: str = "config/config.yaml"):
        """Save configuration to file"""
        config_file = Path(config_path)
        config_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(config_file, 'w') as f:
            yaml.dump(self._config, f, default_flow_style=False)
        
        logger.info(f"Saved config to {config_path}")

# Global config instance
config = Config()

def load_config() -> Config:
    """Load and return config instance"""
    return config


if __name__ == "__main__":
    cfg = load_config()
    print(f"App name: {cfg.get('app.name')}")
    print(f"API port: {cfg.get('api.port')}")