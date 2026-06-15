"""
Pydantic Schemas for API Request/Response Validation
"""
from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any
from enum import Enum
from datetime import datetime

# ============================================
# Enums
# ============================================

class CategoryEnum(str, Enum):
    SOUP = "Soup"
    TEA = "Tea"
    COFFEE = "Coffee"
    SMOOTHIE = "Smoothie"
    JUICE = "Juice"
    MILKSHAKE = "Milkshake"
    DETOX_WATER = "Detox Water"
    HEALTH_DRINK = "Health Drink"

class DifficultyEnum(str, Enum):
    EASY = "Easy"
    MEDIUM = "Medium"
    HARD = "Hard"
    LEGENDARY = "Legendary"

class DietEnum(str, Enum):
    VEGAN = "vegan"
    VEGETARIAN = "vegetarian"
    GLUTEN_FREE = "gluten_free"
    DAIRY_FREE = "dairy_free"
    NUT_FREE = "nut_free"
    KETO = "keto"
    LOW_CALORIE = "low_calorie"
    HIGH_PROTEIN = "high_protein"

class SortOrderEnum(str, Enum):
    ASC = "asc"
    DESC = "desc"

# ============================================
# Request Schemas
# ============================================

class UserPreferences(BaseModel):
    """User preference model"""
    preferred_categories: Optional[List[CategoryEnum]] = None
    preferred_cuisines: Optional[List[str]] = None
    preferred_flavors: Optional[List[str]] = None
    max_prep_time: Optional[int] = Field(None, ge=0, le=180)
    max_calories: Optional[int] = Field(None, ge=0, le=1000)
    min_health_score: Optional[int] = Field(None, ge=0, le=100)
    max_price: Optional[int] = Field(None, ge=0, le=10000)
    preferred_sweetness: Optional[int] = Field(None, ge=1, le=10)
    preferred_spiciness: Optional[int] = Field(None, ge=1, le=10)
    health_focused: bool = False
    budget_focused: bool = False
    
    @validator('preferred_sweetness', 'preferred_spiciness')
    def validate_scale(cls, v):
        if v is not None and (v < 1 or v > 10):
            raise ValueError('Must be between 1 and 10')
        return v

class RecommendationRequest(BaseModel):
    """Recommendation request model"""
    item_id: Optional[str] = Field(None, description="Reference item ID")
    user_id: Optional[str] = Field(None, description="User ID for personalization")
    user_preferences: Optional[UserPreferences] = None
    user_allergies: List[str] = Field(default_factory=list)
    age_group: Optional[str] = Field(None, description="children, teens, adults, seniors")
    max_price: Optional[int] = Field(None, ge=0, description="Maximum price in PKR")
    min_health_score: Optional[int] = Field(None, ge=0, le=100)
    top_k: int = Field(10, ge=1, le=50)
    diversity_factor: float = Field(0.2, ge=0, le=1)
    exclude_items: List[str] = Field(default_factory=list)

class FilterRequest(BaseModel):
    """Filter request model"""
    categories: Optional[List[CategoryEnum]] = None
    cuisines: Optional[List[str]] = None
    countries: Optional[List[str]] = None
    min_health_score: Optional[int] = Field(None, ge=0, le=100)
    max_price: Optional[int] = Field(None, ge=0)
    max_calories: Optional[int] = Field(None, ge=0)
    difficulty: Optional[List[DifficultyEnum]] = None
    dietary: Optional[List[DietEnum]] = None
    sort_by: Optional[str] = Field(None, description="health_score, price_pkr, calories_per_serving")
    sort_order: SortOrderEnum = SortOrderEnum.DESC
    limit: int = Field(50, ge=1, le=200)
    offset: int = Field(0, ge=0)

class BatchRequest(BaseModel):
    """Batch recommendation request"""
    item_ids: List[str] = Field(..., min_items=1, max_items=20)
    top_k_per_item: int = Field(5, ge=1, le=20)

# ============================================
# Response Schemas
# ============================================

class RecommendationResponse(BaseModel):
    """Recommendation response model"""
    item_id: str
    item_name: str
    category: str
    cuisine_origin: str
    health_score: int
    price_pkr: int
    match_score: float
    reason: str
    substitutes: Optional[Dict[str, str]] = None
    image_url: Optional[str] = None
    gif_url: Optional[str] = None

class ItemResponse(BaseModel):
    """Detailed item response"""
    item_id: str
    item_name: str
    category: str
    subcategory: str
    cuisine_origin: str
    country: str
    ingredients: str
    calories_per_serving: int
    health_score: int
    price_pkr: int
    preparation_time: Optional[int] = None
    difficulty: Optional[str] = None
    flavor_notes: Optional[str] = None
    sweetness_level: Optional[int] = None
    spiciness_level: Optional[int] = None
    caffeine_mg: Optional[int] = None
    sugar_g: Optional[int] = None
    protein_g: Optional[int] = None
    contains_dairy: str
    contains_nuts: str
    contains_gluten: str
    suitable_for_children: str
    suitable_for_seniors: str
    available_in_pakistan: str
    image_url: Optional[str] = None
    gif_url: Optional[str] = None

class SearchResult(BaseModel):
    """Search result item"""
    item_id: str
    item_name: str
    category: str
    cuisine_origin: str
    health_score: int
    price_pkr: int
    relevance_score: float

class HealthScoreResponse(BaseModel):
    """Health score breakdown response"""
    item_id: str
    item_name: str
    overall_score: int
    components: Dict[str, float]
    recommendations: List[str]

class CompareResponse(BaseModel):
    """Compare items response"""
    comparison: Dict[str, Any]

class ErrorResponse(BaseModel):
    """Error response model"""
    error: str
    status_code: int
    timestamp: str
    details: Optional[str] = None

class PaginatedResponse(BaseModel):
    """Paginated response wrapper"""
    items: List[Any]
    total: int
    page: int
    page_size: int
    total_pages: int

# ============================================
# Internal Schemas
# ============================================

class UserProfile(BaseModel):
    """User profile for personalization"""
    user_id: str
    preferences: UserPreferences
    allergies: List[str] = []
    age_group: Optional[str] = None
    favorite_items: List[str] = []
    disliked_items: List[str] = []
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

class InteractionEvent(BaseModel):
    """User interaction event"""
    user_id: str
    item_id: str
    event_type: str  # view, click, purchase, like, dislike
    timestamp: datetime = Field(default_factory=datetime.now)
    session_id: Optional[str] = None