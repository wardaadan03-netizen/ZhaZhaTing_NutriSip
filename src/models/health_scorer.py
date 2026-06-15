"""
Health Scorer Module - Calculates and normalizes health scores for items
"""
import pandas as pd
import numpy as np
from typing import Dict, Optional, Tuple, List
from dataclasses import dataclass
from loguru import logger

@dataclass
class HealthScoreBreakdown:
    """Detailed health score breakdown"""
    total_score: int
    nutritional_score: int
    sugar_penalty: int
    calorie_penalty: int
    protein_benefit: int
    prep_benefit: int
    allergy_impact: int
    recommendations: List[str]

class HealthScorer:
    """
    Calculates comprehensive health scores for food and beverage items
    Based on nutritional content, preparation method, and dietary restrictions
    """
    
    # Scoring weights
    WEIGHTS = {
        'sugar': 2.0,      # Sugar penalty multiplier
        'calories': 1.0,   # Calorie penalty multiplier
        'protein': 1.5,    # Protein benefit multiplier
        'prep_time': 1.0,  # Quick prep benefit
        'allergy_free': 1.2  # Allergy-free bonus
    }
    
    # Optimal ranges
    OPTIMAL_RANGES = {
        'calories': (100, 300),      # Optimal calorie range per serving
        'sugar_g': (0, 10),          # Optimal sugar range in grams
        'protein_g': (5, 20),        # Optimal protein range in grams
        'prep_time_min': (5, 20)     # Optimal preparation time in minutes
    }
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Initialize health scorer
        
        Args:
            config: Configuration dictionary for scoring parameters
        """
        self.config = config or self._default_config()
        self._cache = {}
        
    def _default_config(self) -> Dict:
        """Default scoring configuration"""
        return {
            'max_calories': 500,
            'max_sugar_g': 30,
            'min_protein_g': 3,
            'max_prep_time': 45,
            'healthy_threshold': 70,
            'excellent_threshold': 85,
            'poor_threshold': 40
        }
    
    def calculate_score(self, item: pd.Series) -> HealthScoreBreakdown:
        """
        Calculate health score for a single item
        
        Args:
            item: Series containing item data
            
        Returns:
            HealthScoreBreakdown with detailed scores
        """
        # Check cache
        item_id = item.get('item_id', id(item))
        if item_id in self._cache:
            return self._cache[item_id]
        
        # Calculate component scores
        nutritional_score = self._calculate_nutritional_score(item)
        sugar_penalty = self._calculate_sugar_penalty(item)
        calorie_penalty = self._calculate_calorie_penalty(item)
        protein_benefit = self._calculate_protein_benefit(item)
        prep_benefit = self._calculate_prep_benefit(item)
        allergy_impact = self._calculate_allergy_impact(item)
        
        # Calculate total score (100 is perfect)
        total_score = nutritional_score
        total_score -= sugar_penalty
        total_score -= calorie_penalty
        total_score += protein_benefit
        total_score += prep_benefit
        total_score *= allergy_impact / 100
        
        # Ensure score is within 0-100 range
        total_score = max(0, min(100, int(round(total_score))))
        
        # Generate recommendations
        recommendations = self._generate_recommendations(item, {
            'sugar_penalty': sugar_penalty,
            'calorie_penalty': calorie_penalty,
            'protein_benefit': protein_benefit,
            'allergy_impact': allergy_impact
        })
        
        result = HealthScoreBreakdown(
            total_score=total_score,
            nutritional_score=int(nutritional_score),
            sugar_penalty=int(sugar_penalty),
            calorie_penalty=int(calorie_penalty),
            protein_benefit=int(protein_benefit),
            prep_benefit=int(prep_benefit),
            allergy_impact=allergy_impact,
            recommendations=recommendations
        )
        
        # Cache result
        self._cache[item_id] = result
        
        return result
    
    def _calculate_nutritional_score(self, item: pd.Series) -> float:
        """Calculate base nutritional score"""
        score = 100.0
        
        # Penalty for high sugar
        sugar = self._safe_float(item.get('sugar_g_per_serving', 5))
        if sugar > 15:
            score -= (sugar - 15) * 3
        elif sugar > 25:
            score -= (sugar - 25) * 4
        
        # Penalty for high calories
        calories = self._safe_float(item.get('calories_per_serving', 200))
        if calories > 300:
            score -= (calories - 300) * 0.2
        elif calories > 500:
            score -= (calories - 500) * 0.3
        
        # Bonus for good protein
        protein = self._safe_float(item.get('protein_g', 0))
        if protein >= 10:
            score += min(15, protein - 10)
        
        # Bonus for low caffeine (if present)
        caffeine = self._safe_float(item.get('caffeine_mg', 0))
        if caffeine > 0 and caffeine < 100:
            # Coffee/tea moderate caffeine is fine
            pass
        elif caffeine > 150:
            score -= 10
        
        return max(0, min(100, score))
    
    def _calculate_sugar_penalty(self, item: pd.Series) -> float:
        """Calculate penalty for sugar content"""
        sugar = self._safe_float(item.get('sugar_g_per_serving', 5))
        
        if sugar <= 5:
            return 0
        elif sugar <= 10:
            return 5
        elif sugar <= 15:
            return 10
        elif sugar <= 20:
            return 20
        elif sugar <= 30:
            return 30
        else:
            return 50
    
    def _calculate_calorie_penalty(self, item: pd.Series) -> float:
        """Calculate penalty for calorie content"""
        calories = self._safe_float(item.get('calories_per_serving', 200))
        
        if calories <= 150:
            return 0
        elif calories <= 250:
            return 5
        elif calories <= 350:
            return 10
        elif calories <= 450:
            return 15
        elif calories <= 600:
            return 25
        else:
            return 40
    
    def _calculate_protein_benefit(self, item: pd.Series) -> float:
        """Calculate benefit for protein content"""
        protein = self._safe_float(item.get('protein_g', 0))
        
        if protein >= 20:
            return 15
        elif protein >= 15:
            return 10
        elif protein >= 10:
            return 5
        elif protein >= 5:
            return 2
        else:
            return 0
    
    def _calculate_prep_benefit(self, item: pd.Series) -> float:
        """Calculate benefit for quick preparation time"""
        prep_time = self._safe_float(item.get('preparation_time_minutes', 30))
        
        if prep_time <= 10:
            return 10
        elif prep_time <= 20:
            return 5
        elif prep_time <= 30:
            return 2
        elif prep_time <= 45:
            return 0
        else:
            return -5
    
    def _calculate_allergy_impact(self, item: pd.Series) -> float:
        """Calculate impact of common allergens"""
        allergen_count = 0
        
        # Check for common allergens
        if item.get('contains_dairy') == 'Yes':
            allergen_count += 1
        if item.get('contains_nuts') == 'Yes':
            allergen_count += 1
        if item.get('contains_gluten') == 'Yes':
            allergen_count += 1
        if item.get('contains_soy') == 'Yes':
            allergen_count += 1
        if item.get('contains_eggs') == 'Yes':
            allergen_count += 1
        
        if allergen_count == 0:
            return 105  # Bonus for allergy-free
        elif allergen_count == 1:
            return 95
        elif allergen_count == 2:
            return 85
        elif allergen_count == 3:
            return 75
        else:
            return 60
    
    def _generate_recommendations(self, item: pd.Series, scores: Dict) -> List[str]:
        """Generate improvement recommendations"""
        recommendations = []
        
        sugar = self._safe_float(item.get('sugar_g_per_serving', 5))
        if sugar > 15:
            recommendations.append(f"High sugar ({sugar}g). Consider reducing or choosing unsweetened version.")
        
        calories = self._safe_float(item.get('calories_per_serving', 200))
        if calories > 350:
            recommendations.append(f"High calories ({calories}). Consider smaller portion size.")
        
        if scores['allergy_impact'] < 85:
            recommendations.append("Contains common allergens. Check allergy alternatives.")
        
        protein = self._safe_float(item.get('protein_g', 0))
        if protein < 5 and item.get('category') != 'Tea' and item.get('category') != 'Coffee':
            recommendations.append(f"Low protein ({protein}g). Add protein-rich ingredients.")
        
        prep_time = self._safe_float(item.get('preparation_time_minutes', 30))
        if prep_time > 30:
            recommendations.append(f"Long preparation time ({prep_time} min). Try meal prep.")
        
        return recommendations
    
    def _safe_float(self, value, default: float = 0.0) -> float:
        """Safely convert value to float"""
        try:
            if pd.isna(value):
                return default
            return float(value)
        except (ValueError, TypeError):
            return default
    
    def score_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add health scores to entire dataframe"""
        logger.info(f"Scoring {len(df)} items...")
        
        scores = []
        for _, row in df.iterrows():
            score = self.calculate_score(row)
            scores.append(score.total_score)
        
        df = df.copy()
        df['health_score_calculated'] = scores
        
        # Update health_score column if exists
        if 'health_score' in df.columns:
            df['health_score_original'] = df['health_score']
        
        df['health_score'] = scores
        
        logger.info(f"Scoring complete. Avg score: {np.mean(scores):.1f}")
        return df
    
    def get_health_category(self, score: int) -> str:
        """Get health category based on score"""
        if score >= self.config['excellent_threshold']:
            return "Excellent"
        elif score >= self.config['healthy_threshold']:
            return "Healthy"
        elif score >= self.config['poor_threshold']:
            return "Average"
        else:
            return "Poor"
    
    def compare_items(self, item1: pd.Series, item2: pd.Series) -> Dict:
        """Compare health scores of two items"""
        score1 = self.calculate_score(item1)
        score2 = self.calculate_score(item2)
        
        comparison = {
            'item1': {
                'name': item1.get('item_name', 'Item 1'),
                'score': score1.total_score,
                'category': self.get_health_category(score1.total_score)
            },
            'item2': {
                'name': item2.get('item_name', 'Item 2'),
                'score': score2.total_score,
                'category': self.get_health_category(score2.total_score)
            },
            'better_item': 'item1' if score1.total_score > score2.total_score else 'item2',
            'difference': abs(score1.total_score - score2.total_score)
        }
        
        return comparison
    
    def clear_cache(self):
        """Clear the scoring cache"""
        self._cache.clear()
        logger.info("Health scorer cache cleared")


if __name__ == "__main__":
    from src.data.loader import DataLoader
    
    loader = DataLoader()
    df = loader.load_dataset(sample_size=100)
    
    scorer = HealthScorer()
    df_scored = scorer.score_dataframe(df)
    
    print(f"Average health score: {df_scored['health_score'].mean():.1f}")
    print(f"Health categories: {df_scored['health_score'].apply(scorer.get_health_category).value_counts().to_dict()}")