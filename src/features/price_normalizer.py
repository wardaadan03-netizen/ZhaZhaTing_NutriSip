"""
Price Normalizer Module - Normalizes prices across different currencies and markets
"""
import pandas as pd
import numpy as np
from typing import List, Dict, Optional, Tuple
from sklearn.preprocessing import StandardScaler, MinMaxScaler, QuantileTransformer
from loguru import logger

class PriceNormalizer:
    """
    Normalizes prices across different currencies and markets
    Handles PKR to USD conversion, market adjustments, and scaling
    """
    
    # Exchange rates (approximate, update as needed)
    EXCHANGE_RATES = {
        'PKR': 1.0,
        'USD': 280.0,  # 1 USD = 280 PKR
        'EUR': 300.0,  # 1 EUR = 300 PKR
        'GBP': 350.0,  # 1 GBP = 350 PKR
        'INR': 3.4,    # 1 INR = 3.4 PKR
        'JPY': 1.9,    # 1 JPY = 1.9 PKR
        'CNY': 39.0,   # 1 CNY = 39 PKR
        'AED': 76.0,   # 1 AED = 76 PKR
        'SAR': 74.5,   # 1 SAR = 74.5 PKR
        'CAD': 205.0,  # 1 CAD = 205 PKR
        'AUD': 185.0   # 1 AUD = 185 PKR
    }
    
    # Market multipliers for price adjustment
    MARKET_MULTIPLIERS = {
        'local_pakistan': 1.0,
        'imported': 1.5,
        'international_online': 1.2,
        'cafe_restaurant': 2.0,
        'street_food': 0.6,
        'homemade': 0.4
    }
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize price normalizer
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or self._default_config()
        self.scaler = None
        self.fitted = False
        
    def _default_config(self) -> Dict:
        """Default configuration"""
        return {
            'target_currency': 'PKR',
            'normalize_method': 'minmax',  # 'minmax', 'standard', 'quantile'
            'clip_outliers': True,
            'outlier_threshold': 3,
            'market_adjustment': True
        }
    
    def convert_currency(self, price: float, from_currency: str, to_currency: str = 'PKR') -> float:
        """
        Convert price from one currency to another
        
        Args:
            price: Price value
            from_currency: Source currency code
            to_currency: Target currency code
            
        Returns:
            Converted price
        """
        if from_currency == to_currency:
            return price
        
        if from_currency in self.EXCHANGE_RATES and to_currency in self.EXCHANGE_RATES:
            # Convert to PKR first, then to target
            price_in_pkr = price * self.EXCHANGE_RATES[from_currency]
            if to_currency == 'PKR':
                return price_in_pkr
            else:
                return price_in_pkr / self.EXCHANGE_RATES[to_currency]
        
        logger.warning(f"Unknown currency: {from_currency}")
        return price
    
    def apply_market_multiplier(self, price: float, market_type: str) -> float:
        """
        Apply market-based price adjustment
        
        Args:
            price: Base price
            market_type: Type of market (local, imported, cafe, etc.)
            
        Returns:
            Adjusted price
        """
        if not self.config['market_adjustment']:
            return price
        
        multiplier = self.MARKET_MULTIPLIERS.get(market_type, 1.0)
        return price * multiplier
    
    def normalize_prices(self, df: pd.DataFrame, price_col: str = 'price_pkr', fit: bool = True) -> np.ndarray:
        """
        Normalize price values
        
        Args:
            df: DataFrame with price column
            price_col: Name of price column
            fit: Whether to fit the scaler
            
        Returns:
            Normalized price array
        """
        prices = df[price_col].fillna(0).values.reshape(-1, 1)
        
        # Clip outliers
        if self.config['clip_outliers']:
            mean = prices.mean()
            std = prices.std()
            upper_bound = mean + self.config['outlier_threshold'] * std
            prices = np.clip(prices, 0, upper_bound)
        
        # Normalize
        if fit:
            if self.config['normalize_method'] == 'minmax':
                self.scaler = MinMaxScaler()
            elif self.config['normalize_method'] == 'standard':
                self.scaler = StandardScaler()
            elif self.config['normalize_method'] == 'quantile':
                self.scaler = QuantileTransformer(output_distribution='normal')
            else:
                self.scaler = MinMaxScaler()
            
            normalized = self.scaler.fit_transform(prices)
            self.fitted = True
        else:
            if self.scaler is None:
                raise ValueError("Scaler not fitted. Call fit first.")
            normalized = self.scaler.transform(prices)
        
        return normalized.flatten()
    
    def create_price_tiers(self, df: pd.DataFrame, price_col: str = 'price_pkr') -> pd.DataFrame:
        """
        Create price tier categories
        
        Args:
            df: DataFrame with price column
            price_col: Name of price column
            
        Returns:
            DataFrame with price tier column
        """
        df_copy = df.copy()
        
        # Define price tiers based on PKR
        conditions = [
            df_copy[price_col] < 200,
            (df_copy[price_col] >= 200) & (df_copy[price_col] < 400),
            (df_copy[price_col] >= 400) & (df_copy[price_col] < 700),
            (df_copy[price_col] >= 700) & (df_copy[price_col] < 1000),
            df_copy[price_col] >= 1000
        ]
        
        tiers = ['budget', 'economy', 'standard', 'premium', 'luxury']
        
        df_copy['price_tier'] = np.select(conditions, tiers, default='standard')
        
        return df_copy
    
    def calculate_value_score(self, price: float, health_score: float, quality_rating: float = None) -> float:
        """
        Calculate value for money score
        
        Args:
            price: Price in PKR
            health_score: Health score (0-100)
            quality_rating: Quality rating (0-5, optional)
            
        Returns:
            Value score (0-100)
        """
        # Normalize price (lower price = higher score)
        price_score = max(0, min(100, 100 - (price / 20)))
        
        # Health score contribution
        health_contribution = health_score * 0.4
        
        # Quality contribution
        if quality_rating:
            quality_contribution = quality_rating * 20 * 0.3
        else:
            quality_contribution = 0
        
        value_score = (price_score * 0.3) + health_contribution + quality_contribution
        
        return min(100, max(0, value_score))
    
    def get_price_statistics(self, df: pd.DataFrame, price_col: str = 'price_pkr') -> Dict:
        """
        Get price statistics
        
        Args:
            df: DataFrame with price column
            price_col: Name of price column
            
        Returns:
            Dictionary with price statistics
        """
        prices = df[price_col].dropna()
        
        return {
            'min': prices.min(),
            'max': prices.max(),
            'mean': prices.mean(),
            'median': prices.median(),
            'std': prices.std(),
            'q1': prices.quantile(0.25),
            'q3': prices.quantile(0.75),
            'total_items': len(prices)
        }
    
    def get_budget_recommendations(self, df: pd.DataFrame, budget: int, top_k: int = 10) -> pd.DataFrame:
        """
        Get recommendations within budget
        
        Args:
            df: DataFrame with price column
            budget: Maximum budget in PKR
            top_k: Number of recommendations
            
        Returns:
            DataFrame with items within budget, sorted by health score
        """
        budget_df = df[df['price_pkr'] <= budget]
        
        if 'health_score' in budget_df.columns:
            budget_df = budget_df.sort_values('health_score', ascending=False)
        
        return budget_df.head(top_k)
    
    def compare_prices(self, df: pd.DataFrame, item_ids: List[str]) -> Dict:
        """
        Compare prices of multiple items
        
        Args:
            df: DataFrame with price column
            item_ids: List of item IDs to compare
            
        Returns:
            Dictionary with price comparison
        """
        comparison = {}
        
        for item_id in item_ids:
            item = df[df['item_id'] == item_id]
            if not item.empty:
                comparison[item_id] = {
                    'name': item.iloc[0]['item_name'],
                    'price': float(item.iloc[0]['price_pkr']),
                    'health_score': float(item.iloc[0].get('health_score', 0))
                }
        
        if comparison:
            prices = [v['price'] for v in comparison.values()]
            comparison['cheapest'] = min(comparison, key=lambda x: comparison[x]['price'])
            comparison['most_expensive'] = max(comparison, key=lambda x: comparison[x]['price'])
            comparison['average_price'] = sum(prices) / len(prices)
        
        return comparison


if __name__ == "__main__":
    from src.data.loader import DataLoader
    
    loader = DataLoader()
    df = loader.load_dataset(sample_size=500)
    
    normalizer = PriceNormalizer()
    normalized = normalizer.normalize_prices(df, fit=True)
    
    print(f"Normalized prices shape: {normalized.shape}")
    
    df_tiers = normalizer.create_price_tiers(df)
    print(f"Price tier distribution: {df_tiers['price_tier'].value_counts().to_dict()}")
    
    budget_recs = normalizer.get_budget_recommendations(df, budget=300, top_k=5)
    print(f"Budget recommendations: {budget_recs[['item_name', 'price_pkr']].head().to_dict()}")