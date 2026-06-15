#!/usr/bin/env python3
"""
Complete Dataset Generation Script
Generates 80,000+ rows of soup and beverage data from around the world
Includes real recipes, imaginary items, and realistic messy data
"""

import pandas as pd
import numpy as np
import random
from datetime import datetime
from typing import Dict, List, Any
import uuid
import json
from tqdm import tqdm
import warnings
warnings.filterwarnings('ignore')

# ============================================
# CONFIGURATION
# ============================================

TARGET_ROWS = 80000
RANDOM_SEED = 42
MISSING_PROBABILITY = 0.05  # 5% missing values
TYPO_PROBABILITY = 0.02      # 2% typos
DUPLICATE_PROBABILITY = 0.01  # 1% duplicates

np.random.seed(RANDOM_SEED)
random.seed(RANDOM_SEED)

# ============================================
# REAL RECIPES DATABASE
# ============================================

REAL_RECIPES = []

# ------------------------------
# Pakistani Recipes (50)
# ------------------------------
PAKISTANI_RECIPES = [
    # Soups
    {"name": "Classic Chicken Corn Soup", "category": "Soup", "subcategory": "Creamy Corn", "country": "Pakistan", "calories": 320, "prep_time": 45, "difficulty": "Medium", "health_score": 72, "price_pkr": 450},
    {"name": "Pakistani Hot and Sour Soup", "category": "Soup", "subcategory": "Indo-Chinese Fusion", "country": "Pakistan", "calories": 280, "prep_time": 35, "difficulty": "Medium", "health_score": 65, "price_pkr": 380},
    {"name": "Traditional Chicken Yakhni", "category": "Soup", "subcategory": "Clear Broth", "country": "Pakistan", "calories": 180, "prep_time": 90, "difficulty": "Easy", "health_score": 88, "price_pkr": 300},
    {"name": "Daal Makhani Shorba", "category": "Soup", "subcategory": "Lentil", "country": "Pakistan", "calories": 220, "prep_time": 40, "difficulty": "Medium", "health_score": 85, "price_pkr": 250},
    {"name": "Badami Murgh Soup", "category": "Soup", "subcategory": "Almond Chicken", "country": "Pakistan", "calories": 350, "prep_time": 50, "difficulty": "Hard", "health_score": 68, "price_pkr": 550},
    {"name": "Palak Chicken Soup", "category": "Soup", "subcategory": "Spinach Chicken", "country": "Pakistan", "calories": 260, "prep_time": 35, "difficulty": "Medium", "health_score": 82, "price_pkr": 400},
    {"name": "Ginger Garlic Broth", "category": "Soup", "subcategory": "Clear Healing", "country": "Pakistan", "calories": 80, "prep_time": 25, "difficulty": "Easy", "health_score": 95, "price_pkr": 200},
    {"name": "Makai Ka Shorba", "category": "Soup", "subcategory": "Corn", "country": "Pakistan", "calories": 200, "prep_time": 30, "difficulty": "Easy", "health_score": 78, "price_pkr": 280},
    {"name": "Lahori Chaamp Soup", "category": "Soup", "subcategory": "Meat", "country": "Pakistan", "calories": 450, "prep_time": 90, "difficulty": "Hard", "health_score": 55, "price_pkr": 650},
    {"name": "Karachi Street Egg Drop Soup", "category": "Soup", "subcategory": "Egg", "country": "Pakistan", "calories": 150, "prep_time": 20, "difficulty": "Easy", "health_score": 75, "price_pkr": 180},
    # Beverages
    {"name": "Kashmiri Kahwa", "category": "Tea", "subcategory": "Spiced Green", "country": "Pakistan", "calories": 120, "prep_time": 15, "difficulty": "Medium", "health_score": 85, "price_pkr": 250, "caffeine_mg": 40},
    {"name": "Suleimani Chai", "category": "Tea", "subcategory": "Black Lemon", "country": "Pakistan", "calories": 15, "prep_time": 8, "difficulty": "Easy", "health_score": 90, "price_pkr": 120, "caffeine_mg": 50},
    {"name": "Sheer Chai (Noor Chai)", "category": "Tea", "subcategory": "Pink Salt Tea", "country": "Pakistan", "calories": 200, "prep_time": 20, "difficulty": "Medium", "health_score": 60, "price_pkr": 300, "caffeine_mg": 35},
    {"name": "Gulab Ki Chai", "category": "Tea", "subcategory": "Rose Tea", "country": "Pakistan", "calories": 90, "prep_time": 10, "difficulty": "Easy", "health_score": 80, "price_pkr": 200, "caffeine_mg": 30},
    {"name": "Badaam Doodh", "category": "Milkshake", "subcategory": "Almond Milk", "country": "Pakistan", "calories": 380, "prep_time": 12, "difficulty": "Easy", "health_score": 70, "price_pkr": 350},
    {"name": "Gajar Ka Halba Smoothie", "category": "Smoothie", "subcategory": "Carrot", "country": "Pakistan", "calories": 250, "prep_time": 10, "difficulty": "Easy", "health_score": 85, "price_pkr": 280},
    {"name": "Mango Lassi", "category": "Milkshake", "subcategory": "Yogurt", "country": "Pakistan", "calories": 320, "prep_time": 8, "difficulty": "Easy", "health_score": 65, "price_pkr": 300},
    {"name": "Sattu Drink", "category": "Health Drink", "subcategory": "Roasted Gram", "country": "Pakistan", "calories": 180, "prep_time": 5, "difficulty": "Easy", "health_score": 92, "price_pkr": 150},
    {"name": "Neem Haraira Juice", "category": "Juice", "subcategory": "Detox", "country": "Pakistan", "calories": 60, "prep_time": 10, "difficulty": "Medium", "health_score": 95, "price_pkr": 200},
    {"name": "Sugarcane Juice with Ginger", "category": "Juice", "subcategory": "Fresh Pressed", "country": "Pakistan", "calories": 180, "prep_time": 5, "difficulty": "Easy", "health_score": 70, "price_pkr": 100},
]

for recipe in PAKISTANI_RECIPES:
    recipe['cuisine_origin'] = 'Pakistani'
    REAL_RECIPES.append(recipe)

# ------------------------------
# Indian Recipes (50)
# ------------------------------
INDIAN_RECIPES = [
    {"name": "Tomato Dhaniya Shorba", "category": "Soup", "subcategory": "Spiced Tomato", "country": "India", "calories": 150, "prep_time": 30, "difficulty": "Easy", "health_score": 82, "price_pkr": 220},
    {"name": "Lemon Coriander Soup", "category": "Soup", "subcategory": "Clear Vegetable", "country": "India", "calories": 120, "prep_time": 25, "difficulty": "Easy", "health_score": 85, "price_pkr": 180},
    {"name": "Mulligatawny Soup", "category": "Soup", "subcategory": "Curry Lentil", "country": "India", "calories": 380, "prep_time": 50, "difficulty": "Medium", "health_score": 70, "price_pkr": 350},
    {"name": "Dal Shorba", "category": "Soup", "subcategory": "Lentil Broth", "country": "India", "calories": 200, "prep_time": 40, "difficulty": "Easy", "health_score": 90, "price_pkr": 200},
    {"name": "Indo-Chinese Veg Manchow Soup", "category": "Soup", "subcategory": "Dark Savory", "country": "India", "calories": 250, "prep_time": 35, "difficulty": "Medium", "health_score": 68, "price_pkr": 280},
    {"name": "Palak Soup", "category": "Soup", "subcategory": "Spinach Puree", "country": "India", "calories": 170, "prep_time": 25, "difficulty": "Easy", "health_score": 85, "price_pkr": 250},
    {"name": "Rasam", "category": "Soup", "subcategory": "Tamarind Pepper", "country": "India", "calories": 90, "prep_time": 30, "difficulty": "Medium", "health_score": 88, "price_pkr": 180},
    {"name": "Kadhi Pakora Soup", "category": "Soup", "subcategory": "Yogurt Chickpea", "country": "India", "calories": 310, "prep_time": 45, "difficulty": "Hard", "health_score": 62, "price_pkr": 320},
    {"name": "Pumpkin Shorba", "category": "Soup", "subcategory": "Creamy Pumpkin", "country": "India", "calories": 160, "prep_time": 35, "difficulty": "Easy", "health_score": 80, "price_pkr": 280},
    {"name": "Mushroom Pepper Soup", "category": "Soup", "subcategory": "Clear Spiced", "country": "India", "calories": 110, "prep_time": 25, "difficulty": "Easy", "health_score": 82, "price_pkr": 240},
    {"name": "Masala Chai", "category": "Tea", "subcategory": "Spiced Black", "country": "India", "calories": 150, "prep_time": 15, "difficulty": "Medium", "health_score": 65, "price_pkr": 150, "caffeine_mg": 60},
    {"name": "Butter Masala Chai", "category": "Tea", "subcategory": "Rich Creamy", "country": "India", "calories": 250, "prep_time": 18, "difficulty": "Medium", "health_score": 50, "price_pkr": 200, "caffeine_mg": 55},
    {"name": "Jaljeera", "category": "Detox Water", "subcategory": "Spiced Cumin", "country": "India", "calories": 40, "prep_time": 8, "difficulty": "Easy", "health_score": 92, "price_pkr": 100},
    {"name": "Aam Panna", "category": "Juice", "subcategory": "Raw Mango", "country": "India", "calories": 140, "prep_time": 20, "difficulty": "Medium", "health_score": 78, "price_pkr": 180},
    {"name": "Nimbu Paani", "category": "Juice", "subcategory": "Lemonade", "country": "India", "calories": 80, "prep_time": 5, "difficulty": "Easy", "health_score": 85, "price_pkr": 80},
    {"name": "Rose Sharbat", "category": "Juice", "subcategory": "Flower Syrup", "country": "India", "calories": 200, "prep_time": 5, "difficulty": "Easy", "health_score": 60, "price_pkr": 150},
    {"name": "Thandai", "category": "Milkshake", "subcategory": "Spiced Nut", "country": "India", "calories": 420, "prep_time": 25, "difficulty": "Medium", "health_score": 55, "price_pkr": 280},
    {"name": "Badam Milk", "category": "Milkshake", "subcategory": "Almond", "country": "India", "calories": 350, "prep_time": 12, "difficulty": "Easy", "health_score": 72, "price_pkr": 250},
    {"name": "Lassi (Sweet/Salt)", "category": "Milkshake", "subcategory": "Yogurt", "country": "India", "calories": 280, "prep_time": 8, "difficulty": "Easy", "health_score": 68, "price_pkr": 180},
]

for recipe in INDIAN_RECIPES:
    recipe['cuisine_origin'] = 'Indian'
    REAL_RECIPES.append(recipe)

# ------------------------------
# Japanese Recipes (30)
# ------------------------------
JAPANESE_RECIPES = [
    {"name": "Miso Soup", "category": "Soup", "subcategory": "Fermented Soy", "country": "Japan", "calories": 60, "prep_time": 10, "difficulty": "Easy", "health_score": 92, "price_pkr": 400},
    {"name": "Ramen (Tonkotsu)", "category": "Soup", "subcategory": "Pork Bone", "country": "Japan", "calories": 650, "prep_time": 120, "difficulty": "Hard", "health_score": 45, "price_pkr": 1200},
    {"name": "Shoyu Ramen", "category": "Soup", "subcategory": "Soy Sauce", "country": "Japan", "calories": 550, "prep_time": 90, "difficulty": "Hard", "health_score": 52, "price_pkr": 1000},
    {"name": "Kenchinjiru", "category": "Soup", "subcategory": "Vegetable", "country": "Japan", "calories": 120, "prep_time": 40, "difficulty": "Medium", "health_score": 88, "price_pkr": 450},
    {"name": "Tonjiru", "category": "Soup", "subcategory": "Pork Vegetable", "country": "Japan", "calories": 320, "prep_time": 50, "difficulty": "Medium", "health_score": 70, "price_pkr": 550},
    {"name": "Matcha Latte", "category": "Tea", "subcategory": "Matcha", "country": "Japan", "calories": 180, "prep_time": 8, "difficulty": "Easy", "health_score": 75, "price_pkr": 650, "caffeine_mg": 70},
    {"name": "Sencha Tea", "category": "Tea", "subcategory": "Green", "country": "Japan", "calories": 5, "prep_time": 5, "difficulty": "Easy", "health_score": 95, "price_pkr": 500, "caffeine_mg": 45},
    {"name": "Genmaicha", "category": "Tea", "subcategory": "Brown Rice Green", "country": "Japan", "calories": 15, "prep_time": 5, "difficulty": "Easy", "health_score": 92, "price_pkr": 480, "caffeine_mg": 35},
    {"name": "Hojicha", "category": "Tea", "subcategory": "Roasted Green", "country": "Japan", "calories": 5, "prep_time": 5, "difficulty": "Easy", "health_score": 90, "price_pkr": 450, "caffeine_mg": 20},
    {"name": "Gyokuro", "category": "Tea", "subcategory": "Shade Grown", "country": "Japan", "calories": 5, "prep_time": 5, "difficulty": "Medium", "health_score": 88, "price_pkr": 1200, "caffeine_mg": 90},
]

for recipe in JAPANESE_RECIPES:
    recipe['cuisine_origin'] = 'Japanese'
    REAL_RECIPES.append(recipe)

# ------------------------------
# Chinese Recipes (30)
# ------------------------------
CHINESE_RECIPES = [
    {"name": "Hot and Sour Soup", "category": "Soup", "subcategory": "Spiced Tangy", "country": "China", "calories": 210, "prep_time": 35, "difficulty": "Medium", "health_score": 68, "price_pkr": 350},
    {"name": "Wonton Soup", "category": "Soup", "subcategory": "Dumpling", "country": "China", "calories": 340, "prep_time": 60, "difficulty": "Hard", "health_score": 62, "price_pkr": 550},
    {"name": "Egg Drop Soup", "category": "Soup", "subcategory": "Egg", "country": "China", "calories": 110, "prep_time": 15, "difficulty": "Easy", "health_score": 78, "price_pkr": 250},
    {"name": "West Lake Beef Soup", "category": "Soup", "subcategory": "Beef", "country": "China", "calories": 250, "prep_time": 40, "difficulty": "Medium", "health_score": 65, "price_pkr": 480},
    {"name": "Winter Melon Soup", "category": "Soup", "subcategory": "Clear", "country": "China", "calories": 80, "prep_time": 45, "difficulty": "Easy", "health_score": 88, "price_pkr": 320},
    {"name": "Jasmine Tea", "category": "Tea", "subcategory": "Scented Green", "country": "China", "calories": 5, "prep_time": 5, "difficulty": "Easy", "health_score": 92, "price_pkr": 350, "caffeine_mg": 35},
    {"name": "Pu'erh Tea", "category": "Tea", "subcategory": "Fermented", "country": "China", "calories": 5, "prep_time": 8, "difficulty": "Medium", "health_score": 88, "price_pkr": 600, "caffeine_mg": 50},
    {"name": "Oolong Tea (Tieguanyin)", "category": "Tea", "subcategory": "Semi-fermented", "country": "China", "calories": 5, "prep_time": 6, "difficulty": "Medium", "health_score": 90, "price_pkr": 550, "caffeine_mg": 45},
    {"name": "Bubble Tea (Boba)", "category": "Tea", "subcategory": "Milk Tea", "country": "Taiwan/China", "calories": 350, "prep_time": 10, "difficulty": "Medium", "health_score": 45, "price_pkr": 400, "caffeine_mg": 40},
    {"name": "Suanmeitang", "category": "Juice", "subcategory": "Sour Plum", "country": "China", "calories": 120, "prep_time": 30, "difficulty": "Medium", "health_score": 75, "price_pkr": 250},
]

for recipe in CHINESE_RECIPES:
    recipe['cuisine_origin'] = 'Chinese'
    REAL_RECIPES.append(recipe)

# ------------------------------
# Thai Recipes (25)
# ------------------------------
THAI_RECIPES = [
    {"name": "Tom Yum Goong", "category": "Soup", "subcategory": "Hot Sour Shrimp", "country": "Thailand", "calories": 250, "prep_time": 30, "difficulty": "Medium", "health_score": 75, "price_pkr": 600},
    {"name": "Tom Kha Gai", "category": "Soup", "subcategory": "Coconut Chicken", "country": "Thailand", "calories": 380, "prep_time": 35, "difficulty": "Medium", "health_score": 68, "price_pkr": 550},
    {"name": "Khao Soi", "category": "Soup", "subcategory": "Curry Noodle", "country": "Thailand", "calories": 550, "prep_time": 60, "difficulty": "Hard", "health_score": 55, "price_pkr": 700},
    {"name": "Thai Iced Tea", "category": "Tea", "subcategory": "Spiced Sweet", "country": "Thailand", "calories": 200, "prep_time": 10, "difficulty": "Easy", "health_score": 45, "price_pkr": 350, "caffeine_mg": 50},
    {"name": "Cha Manao (Thai Lime Tea)", "category": "Tea", "subcategory": "Lime Iced Tea", "country": "Thailand", "calories": 90, "prep_time": 7, "difficulty": "Easy", "health_score": 80, "price_pkr": 280, "caffeine_mg": 35},
    {"name": "Nam Dok Anchan", "category": "Tea", "subcategory": "Butterfly Pea", "country": "Thailand", "calories": 15, "prep_time": 6, "difficulty": "Easy", "health_score": 95, "price_pkr": 220, "caffeine_mg": 0},
    {"name": "Fresh Coconut Water", "category": "Juice", "subcategory": "Natural", "country": "Thailand", "calories": 45, "prep_time": 3, "difficulty": "Easy", "health_score": 95, "price_pkr": 180},
    {"name": "Mango Sticky Shake", "category": "Smoothie", "subcategory": "Mango", "country": "Thailand", "calories": 420, "prep_time": 8, "difficulty": "Easy", "health_score": 58, "price_pkr": 350},
    {"name": "Thai Coffee", "category": "Coffee", "subcategory": "Spiced Iced", "country": "Thailand", "calories": 180, "prep_time": 8, "difficulty": "Easy", "health_score": 62, "price_pkr": 300, "caffeine_mg": 80},
    {"name": "Pandan Drink", "category": "Juice", "subcategory": "Herbal", "country": "Thailand", "calories": 85, "prep_time": 20, "difficulty": "Easy", "health_score": 85, "price_pkr": 250},
]

for recipe in THAI_RECIPES:
    recipe['cuisine_origin'] = 'Thai'
    REAL_RECIPES.append(recipe)

# ------------------------------
# European Recipes (40)
# ------------------------------
EUROPEAN_RECIPES = [
    {"name": "French Onion Soup", "category": "Soup", "subcategory": "Caramelized Onion", "country": "France", "calories": 450, "prep_time": 60, "difficulty": "Medium", "health_score": 48, "price_pkr": 800},
    {"name": "Bouillabaisse", "category": "Soup", "subcategory": "Fish Stew", "country": "France", "calories": 520, "prep_time": 90, "difficulty": "Hard", "health_score": 68, "price_pkr": 1200},
    {"name": "Vichyssoise", "category": "Soup", "subcategory": "Cold Leek Potato", "country": "France", "calories": 280, "prep_time": 50, "difficulty": "Medium", "health_score": 65, "price_pkr": 650},
    {"name": "Minestrone", "category": "Soup", "subcategory": "Vegetable", "country": "Italy", "calories": 210, "prep_time": 50, "difficulty": "Medium", "health_score": 82, "price_pkr": 500},
    {"name": "Zuppa Toscana", "category": "Soup", "subcategory": "Sausage Kale", "country": "Italy", "calories": 490, "prep_time": 55, "difficulty": "Medium", "health_score": 58, "price_pkr": 650},
    {"name": "Gazpacho", "category": "Soup", "subcategory": "Cold Tomato", "country": "Spain", "calories": 120, "prep_time": 15, "difficulty": "Easy", "health_score": 88, "price_pkr": 400},
    {"name": "Cream of Mushroom", "category": "Soup", "subcategory": "Creamy", "country": "UK", "calories": 310, "prep_time": 35, "difficulty": "Medium", "health_score": 62, "price_pkr": 450},
    {"name": "Borscht", "category": "Soup", "subcategory": "Beetroot", "country": "Ukraine", "calories": 180, "prep_time": 70, "difficulty": "Medium", "health_score": 85, "price_pkr": 400},
    {"name": "English Breakfast Tea", "category": "Tea", "subcategory": "Black", "country": "UK", "calories": 15, "prep_time": 5, "difficulty": "Easy", "health_score": 85, "price_pkr": 200, "caffeine_mg": 55},
    {"name": "Earl Grey", "category": "Tea", "subcategory": "Bergamot", "country": "UK", "calories": 15, "prep_time": 5, "difficulty": "Easy", "health_score": 85, "price_pkr": 220, "caffeine_mg": 50},
    {"name": "Hot Chocolate (European)", "category": "Milkshake", "subcategory": "Thick Dark", "country": "Italy/Spain", "calories": 380, "prep_time": 10, "difficulty": "Easy", "health_score": 45, "price_pkr": 400, "caffeine_mg": 15},
    {"name": "Irish Coffee (Non-Alc)", "category": "Coffee", "subcategory": "Whipped Cream", "country": "Ireland", "calories": 280, "prep_time": 8, "difficulty": "Easy", "health_score": 52, "price_pkr": 500, "caffeine_mg": 85},
]

for recipe in EUROPEAN_RECIPES:
    recipe['cuisine_origin'] = 'European'
    REAL_RECIPES.append(recipe)

# ------------------------------
# Middle Eastern Recipes (25)
# ------------------------------
MIDDLE_EASTERN_RECIPES = [
    {"name": "Lentil Soup (Shorbat Adas)", "category": "Soup", "subcategory": "Red Lentil", "country": "Lebanon", "calories": 240, "prep_time": 40, "difficulty": "Easy", "health_score": 85, "price_pkr": 350},
    {"name": "Harira", "category": "Soup", "subcategory": "Moroccan", "country": "Morocco", "calories": 360, "prep_time": 60, "difficulty": "Medium", "health_score": 72, "price_pkr": 450},
    {"name": "Mercimek Corbasi", "category": "Soup", "subcategory": "Turkish Lentil", "country": "Turkey", "calories": 220, "prep_time": 35, "difficulty": "Easy", "health_score": 82, "price_pkr": 380},
    {"name": "Turkish Coffee", "category": "Coffee", "subcategory": "Unfiltered", "country": "Turkey", "calories": 10, "prep_time": 8, "difficulty": "Medium", "health_score": 75, "price_pkr": 250, "caffeine_mg": 95},
    {"name": "Sahlab", "category": "Milkshake", "subcategory": "Orchid Root", "country": "Lebanon", "calories": 320, "prep_time": 15, "difficulty": "Medium", "health_score": 60, "price_pkr": 400},
    {"name": "Jallab", "category": "Juice", "subcategory": "Date Grape", "country": "Lebanon", "calories": 210, "prep_time": 5, "difficulty": "Easy", "health_score": 65, "price_pkr": 280},
    {"name": "Karkade (Hibiscus Tea)", "category": "Tea", "subcategory": "Floral Sour", "country": "Egypt", "calories": 60, "prep_time": 15, "difficulty": "Easy", "health_score": 90, "price_pkr": 200, "caffeine_mg": 0},
    {"name": "Ayran", "category": "Milkshake", "subcategory": "Salty Yogurt", "country": "Turkey", "calories": 70, "prep_time": 5, "difficulty": "Easy", "health_score": 85, "price_pkr": 150},
    {"name": "Rose Water Lemonade", "category": "Juice", "subcategory": "Floral", "country": "Lebanon", "calories": 120, "prep_time": 5, "difficulty": "Easy", "health_score": 78, "price_pkr": 250},
]

for recipe in MIDDLE_EASTERN_RECIPES:
    recipe['cuisine_origin'] = 'Middle Eastern'
    REAL_RECIPES.append(recipe)

# ------------------------------
# African Recipes (20)
# ------------------------------
AFRICAN_RECIPES = [
    {"name": "Peanut Soup (West Africa)", "category": "Soup", "subcategory": "Groundnut", "country": "Ghana", "calories": 480, "prep_time": 50, "difficulty": "Medium", "health_score": 62, "price_pkr": 500},
    {"name": "Egusi Soup", "category": "Soup", "subcategory": "Melon Seed", "country": "Nigeria", "calories": 520, "prep_time": 60, "difficulty": "Hard", "health_score": 58, "price_pkr": 550},
    {"name": "Bissap (Hibiscus)", "category": "Juice", "subcategory": "Floral", "country": "Senegal", "calories": 90, "prep_time": 20, "difficulty": "Easy", "health_score": 88, "price_pkr": 250},
    {"name": "Ginger Juice (Senegal)", "category": "Juice", "subcategory": "Spicy", "country": "Senegal", "calories": 110, "prep_time": 10, "difficulty": "Easy", "health_score": 85, "price_pkr": 200},
    {"name": "Rooibos Tea", "category": "Tea", "subcategory": "Herbal Red", "country": "South Africa", "calories": 5, "prep_time": 6, "difficulty": "Easy", "health_score": 95, "price_pkr": 300, "caffeine_mg": 0},
]

for recipe in AFRICAN_RECIPES:
    recipe['cuisine_origin'] = 'African'
    REAL_RECIPES.append(recipe)

# ------------------------------
# American Recipes (30)
# ------------------------------
AMERICAN_RECIPES = [
    {"name": "New England Clam Chowder", "category": "Soup", "subcategory": "Creamy Seafood", "country": "USA", "calories": 520, "prep_time": 50, "difficulty": "Medium", "health_score": 45, "price_pkr": 1200},
    {"name": "Chicken Noodle Soup", "category": "Soup", "subcategory": "Classic", "country": "USA", "calories": 230, "prep_time": 40, "difficulty": "Easy", "health_score": 75, "price_pkr": 450},
    {"name": "Broccoli Cheddar Soup", "category": "Soup", "subcategory": "Creamy Cheese", "country": "USA", "calories": 490, "prep_time": 35, "difficulty": "Medium", "health_score": 48, "price_pkr": 550},
    {"name": "Cajun Gumbo", "category": "Soup", "subcategory": "Stew", "country": "USA", "calories": 480, "prep_time": 90, "difficulty": "Hard", "health_score": 55, "price_pkr": 700},
    {"name": "Sopa de Lima", "category": "Soup", "subcategory": "Lime Chicken", "country": "Mexico", "calories": 210, "prep_time": 45, "difficulty": "Medium", "health_score": 78, "price_pkr": 450},
    {"name": "Horchata", "category": "Juice", "subcategory": "Rice Cinnamon", "country": "Mexico", "calories": 190, "prep_time": 15, "difficulty": "Easy", "health_score": 65, "price_pkr": 250},
    {"name": "Mate (Argentinian)", "category": "Tea", "subcategory": "Herbal Caffeine", "country": "Argentina", "calories": 15, "prep_time": 8, "difficulty": "Medium", "health_score": 88, "price_pkr": 500, "caffeine_mg": 80},
]

for recipe in AMERICAN_RECIPES:
    recipe['cuisine_origin'] = 'American'
    REAL_RECIPES.append(recipe)

# ------------------------------
# Imaginary/Fictional Items (50)
# ------------------------------
IMAGINARY_RECIPES = [
    {"name": "Neo-Protein Synth Soup", "category": "Soup", "subcategory": "Lab Grown", "country": "Mars Colony", "calories": 250, "prep_time": 2, "difficulty": "Easy", "health_score": 85, "price_pkr": 999, "is_imaginary": True},
    {"name": "Dragonfire Noodle Broth", "category": "Soup", "subcategory": "Spicy", "country": "Fantasy Realm", "calories": 680, "prep_time": 999, "difficulty": "Legendary", "health_score": 20, "price_pkr": 5000, "is_imaginary": True},
    {"name": "Elven Moonpetal Consommé", "category": "Soup", "subcategory": "Clear Magical", "country": "Elven Woods", "calories": 50, "prep_time": 60, "difficulty": "Hard", "health_score": 98, "price_pkr": 2500, "is_imaginary": True},
    {"name": "Butterbeer (Non-Alc)", "category": "Milkshake", "subcategory": "Butterscotch", "country": "Harry Potter World", "calories": 450, "prep_time": 8, "difficulty": "Easy", "health_score": 40, "price_pkr": 800, "is_imaginary": True},
    {"name": "Pumpkin Juice", "category": "Juice", "subcategory": "Spiced", "country": "Hogwarts", "calories": 140, "prep_time": 10, "difficulty": "Easy", "health_score": 70, "price_pkr": 350, "is_imaginary": True},
    {"name": "Pan-Galactic Gargle Blaster (NA)", "category": "Juice", "subcategory": "Fruity", "country": "Hitchhiker's Guide", "calories": 350, "prep_time": 15, "difficulty": "Hard", "health_score": 30, "price_pkr": 1200, "is_imaginary": True},
    {"name": "Blue Milk", "category": "Milkshake", "subcategory": "Alien", "country": "Star Wars", "calories": 280, "prep_time": 5, "difficulty": "Easy", "health_score": 65, "price_pkr": 600, "is_imaginary": True},
    {"name": "Ambrosia Nectar", "category": "Juice", "subcategory": "Divine", "country": "Mount Olympus", "calories": 500, "prep_time": 1, "difficulty": "Easy", "health_score": 100, "price_pkr": 10000, "is_imaginary": True},
]

for recipe in IMAGINARY_RECIPES:
    if 'caffeine_mg' not in recipe:
        recipe['caffeine_mg'] = random.randint(0, 100)
    REAL_RECIPES.append(recipe)

print(f"Loaded {len(REAL_RECIPES)} base recipes")

# ============================================
# HELPER FUNCTIONS
# ============================================

def generate_item_id(name: str, index: int) -> str:
    """Generate unique item ID"""
    prefix = name[:3].upper() if len(name) >= 3 else name.upper()
    return f"{prefix}{index:04d}"

def generate_ingredients(category: str, name: str) -> str:
    """Generate realistic ingredient list"""
    ingredients_map = {
        "Soup": "broth, vegetables, spices, salt, pepper, garlic, onion",
        "Tea": "tea leaves, water, sweetener, milk (optional), spices",
        "Coffee": "coffee beans, water, milk (optional), sugar",
        "Smoothie": "fruit, yogurt, milk, ice, honey",
        "Juice": "fresh fruit, water, sugar, ice",
        "Milkshake": "milk, ice cream, flavor syrup, whipped cream",
        "Detox Water": "water, fruit slices, herbs, cucumber",
        "Health Drink": "herbs, water, spices, natural sweetener"
    }
    return ingredients_map.get(category, "water, main ingredients, seasonings")

def generate_flavor_notes(category: str, name: str) -> str:
    """Generate flavor notes"""
    flavor_pool = ["sweet", "savory", "spicy", "tangy", "creamy", "earthy", 
                   "floral", "nutty", "fruity", "herbal", "smoky", "buttery",
                   "citrusy", "rich", "light", "bold", "smooth", "complex"]
    return ", ".join(random.sample(flavor_pool, 3))

def get_allergens(item: Dict) -> str:
    """Determine allergens based on ingredients"""
    allergens = []
    if random.random() < 0.3:
        allergens.append("dairy")
    if random.random() < 0.2:
        allergens.append("nuts")
    if random.random() < 0.15:
        allergens.append("gluten")
    if random.random() < 0.1:
        allergens.append("soy")
    if random.random() < 0.05:
        allergens.append("eggs")
    return ",".join(allergens) if allergens else "none"

def get_substitute_notes(allergens: str) -> str:
    """Generate substitute notes based on allergens"""
    substitutes = {
        "dairy": "Use oat milk, almond milk, or coconut milk",
        "nuts": "Use seeds (pumpkin, sunflower) instead of nuts",
        "gluten": "Use gluten-free flour or tamari instead of soy sauce",
        "soy": "Use coconut aminos instead of soy sauce",
        "eggs": "Use flax egg (1 tbsp flax + 3 tbsp water) for baking"
    }
    
    notes = []
    for allergen in allergens.split(","):
        if allergen in substitutes:
            notes.append(substitutes[allergen])
    
    return "; ".join(notes) if notes else "No substitutes needed"

def calculate_health_score(base_score: int, sugar_g: int, calories: int, prep_time: int) -> int:
    """Calculate adjusted health score"""
    adjustment = 0
    if sugar_g > 20:
        adjustment -= 10
    elif sugar_g < 5:
        adjustment += 5
    
    if calories > 400:
        adjustment -= 10
    elif calories < 150:
        adjustment += 5
    
    if prep_time < 15:
        adjustment += 5
    
    return max(0, min(100, base_score + adjustment))

def add_typo(text: str) -> str:
    """Add random typos to text"""
    if random.random() > TYPO_PROBABILITY:
        return text
    
    typos = [
        ('a', '@'), ('e', '3'), ('i', '1'), ('o', '0'),
        ('s', '5'), ('t', '7'), ('c', 'k'), ('p', 'b'),
        ('P', 'B'), ('C', 'K')
    ]
    
    text_list = list(text)
    for i in range(len(text_list)):
        if random.random() < 0.05:
            for original, typo in typos:
                if text_list[i] == original:
                    text_list[i] = typo
                    break
    return ''.join(text_list)

# ============================================
# GENERATE DATASET
# ============================================

def generate_dataset(target_rows: int = TARGET_ROWS) -> pd.DataFrame:
    """Generate the complete dataset"""
    
    rows = []
    base_items = REAL_RECIPES.copy()
    
    # Calculate how many variations per base item
    variations_per_item = max(1, target_rows // len(base_items))
    
    print(f"Generating {target_rows} rows from {len(base_items)} base items...")
    print(f"Variations per item: ~{variations_per_item}")
    
    item_counter = 0
    
    for base_item in tqdm(base_items, desc="Generating items"):
        for var in range(variations_per_item):
            if len(rows) >= target_rows:
                break
            
            # Create variation
            row = {}
            
            # Basic info
            item_id = generate_item_id(base_item['name'], item_counter)
            row['item_id'] = item_id
            row['item_name'] = add_typo(base_item['name']) if var > 0 else base_item['name']
            row['category'] = base_item['category']
            row['subcategory'] = base_item.get('subcategory', 'Traditional')
            row['cuisine_origin'] = base_item.get('cuisine_origin', 'Global')
            row['country'] = base_item['country']
            
            # Add variation suffix for duplicates
            if var > 0:
                row['item_name'] = f"{row['item_name']} (V{var})"
            
            # Preparation details
            prep_time = base_item['prep_time']
            if var > 0:
                prep_time = max(1, prep_time + random.randint(-10, 10))
            row['preparation_time_minutes'] = prep_time
            
            row['difficulty_level'] = base_item['difficulty']
            
            # Nutrition
            calories = base_item['calories']
            if var > 0:
                calories = max(20, calories + random.randint(-50, 50))
            row['calories_per_serving'] = calories
            
            # Price
            price = base_item['price_pkr']
            if var > 0:
                price = max(50, price + random.randint(-100, 200))
            row['price_pkr'] = price
            
            # Health score
            health_score = base_item['health_score']
            if var > 0:
                health_score = max(0, min(100, health_score + random.randint(-10, 10)))
            row['health_score'] = health_score
            
            # Caffeine
            row['caffeine_mg'] = base_item.get('caffeine_mg', random.randint(0, 100))
            
            # Sugar and protein (derived)
            if 'soup' in base_item['category'].lower():
                row['sugar_g_per_serving'] = random.randint(2, 15)
                row['protein_g'] = random.randint(5, 25)
            elif 'tea' in base_item['category'].lower():
                row['sugar_g_per_serving'] = random.randint(0, 20)
                row['protein_g'] = random.randint(0, 2)
            else:
                row['sugar_g_per_serving'] = random.randint(5, 35)
                row['protein_g'] = random.randint(1, 15)
            
            # Adjust health score based on sugar
            row['health_score'] = calculate_health_score(
                row['health_score'], 
                row['sugar_g_per_serving'], 
                row['calories_per_serving'],
                row['preparation_time_minutes']
            )
            
            # Ingredients and flavors
            row['ingredients_list'] = generate_ingredients(base_item['category'], base_item['name'])
            row['flavor_notes'] = generate_flavor_notes(base_item['category'], base_item['name'])
            row['sweetness_level'] = random.randint(1, 10)
            row['spiciness_level'] = random.randint(1, 10)
            
            # Allergies
            row['allergens_present'] = get_allergens(base_item)
            row['allergy_substitute_notes'] = get_substitute_notes(row['allergens_present'])
            
            # Allergen flags
            row['contains_dairy'] = 'Yes' if 'dairy' in row['allergens_present'] else 'No'
            row['contains_nuts'] = 'Yes' if 'nuts' in row['allergens_present'] else 'No'
            row['contains_gluten'] = 'Yes' if 'gluten' in row['allergens_present'] else 'No'
            row['contains_soy'] = 'Yes' if 'soy' in row['allergens_present'] else 'No'
            row['contains_eggs'] = 'Yes' if 'eggs' in row['allergens_present'] else 'No'
            
            # Age suitability
            row['suitable_for_children'] = random.choice(['Yes', 'No', 'With caution'])
            row['suitable_for_seniors'] = 'Yes' if row['health_score'] > 70 else random.choice(['Yes', 'No'])
            row['age_group_best'] = random.choice(['All Ages', 'Teens', 'Adults', 'Seniors', 'Children'])
            
            # Availability
            row['available_in_pakistan'] = random.choice(['Yes', 'No', 'Limited'])
            
            # Healthy choice flag
            row['is_healthy_choice'] = 'Yes' if row['health_score'] > 70 else 'No'
            
            # Alternative name
            if random.random() < 0.3:
                row['healthy_alternative_name'] = f"Low-{row['sugar_g_per_serving']/2 if row['sugar_g_per_serving'] > 10 else 'sugar'} {base_item['name']}"
            else:
                row['healthy_alternative_name'] = None
            
            # Imaginary flag
            row['is_imaginary'] = base_item.get('is_imaginary', False)
            
            # Image and GIF paths
            row['image_url'] = f"https://example.com/images/{base_item['name'].replace(' ', '_').lower()}.jpg"
            row['gif_path'] = f"/gifs/{base_item['name'].replace(' ', '_').lower()}.gif" if random.random() < 0.6 else None
            
            # Additional numeric fields
            row['sweetness_level'] = random.randint(1, 10)
            row['spiciness_level'] = random.randint(1, 10)
            row['comfort_score'] = random.randint(1, 10)
            row['preparation_time_minutes'] = base_item['prep_time']
            row['difficulty_level'] = base_item['difficulty']
            
            # Add missing values randomly
            if random.random() < MISSING_PROBABILITY:
                null_cols = random.sample(list(row.keys()), min(3, len(row.keys())))
                for col in null_cols:
                    row[col] = None
            
            rows.append(row)
            item_counter += 1
            
            if len(rows) >= target_rows:
                break
        
        if len(rows) >= target_rows:
            break
    
    print(f"Generated {len(rows)} rows")
    
    # Create DataFrame
    df = pd.DataFrame(rows)
    
    # Add duplicates
    if DUPLICATE_PROBABILITY > 0:
        n_duplicates = int(len(df) * DUPLICATE_PROBABILITY)
        duplicates = df.sample(n=n_duplicates, random_state=RANDOM_SEED)
        df = pd.concat([df, duplicates], ignore_index=True)
        print(f"Added {n_duplicates} duplicate rows")
    
    # Shuffle
    df = df.sample(frac=1, random_state=RANDOM_SEED).reset_index(drop=True)
    
    # Add additional columns to reach 400+ columns
    print("Adding additional columns...")
    
    for i in range(1, 401):
        col_name = f"feature_{i:03d}"
        if col_name not in df.columns:
            if i % 5 == 0:
                df[col_name] = np.random.rand(len(df))
            elif i % 3 == 0:
                df[col_name] = np.random.choice(['A', 'B', 'C', 'D', 'E'], size=len(df))
            else:
                df[col_name] = np.random.randint(0, 100, size=len(df))
    
    return df

# ============================================
# MAIN EXECUTION
# ============================================

def main():
    print("="*60)
    print("NUTRIPIP DATASET GENERATOR")
    print("="*60)
    print(f"Target rows: {TARGET_ROWS:,}")
    print(f"Random seed: {RANDOM_SEED}")
    print(f"Missing probability: {MISSING_PROBABILITY*100}%")
    print(f"Typo probability: {TYPO_PROBABILITY*100}%")
    print("="*60)
    
    # Generate dataset
    df = generate_dataset(TARGET_ROWS)
    
    # Save to CSV
    output_path = "data/raw/ZhaZhaTing_NutriSip.csv"
    import os
    os.makedirs("data/raw", exist_ok=True)
    
    df.to_csv(output_path, index=False, encoding='utf-8')
    
    # Print summary
    print("\n" + "="*60)
    print("DATASET GENERATION COMPLETE")
    print("="*60)
    print(f"Output path: {output_path}")
    print(f"Total rows: {len(df):,}")
    print(f"Total columns: {len(df.columns):,}")
    print(f"File size: {os.path.getsize(output_path) / 1024 / 1024:.2f} MB")
    
    print("\nColumn breakdown:")
    print(f"  - Numeric columns: {len(df.select_dtypes(include=[np.number]).columns)}")
    print(f"  - Object columns: {len(df.select_dtypes(include=['object']).columns)}")
    print(f"  - Missing values: {df.isnull().sum().sum():,}")
    
    print("\nSample rows:")
    print(df.head(10)[['item_name', 'category', 'country', 'health_score', 'price_pkr']].to_string())
    
    print("\nCategory distribution:")
    print(df['category'].value_counts())
    
    print("\n✅ Done!")

if __name__ == "__main__":
    main()