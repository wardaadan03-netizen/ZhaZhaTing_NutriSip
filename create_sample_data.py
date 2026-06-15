
import pandas as pd
import numpy as np
from pathlib import Path

# Real recipe names
soup_names = [
    'Classic Chicken Corn Soup', 'Pakistani Hot and Sour Soup', 'Traditional Chicken Yakhni',
    'Tomato Dhaniya Shorba', 'Lemon Coriander Soup', 'Mulligatawny Soup', 'Dal Shorba',
    'Indo-Chinese Veg Manchow Soup', 'Palak Soup', 'Miso Soup', 'Tom Yum Goong',
    'French Onion Soup', 'Minestrone', 'Cream of Mushroom', 'New England Clam Chowder'
]

tea_names = [
    'Kashmiri Kahwa', 'Masala Chai', 'Matcha Latte', 'Moroccan Mint Tea', 'English Breakfast Tea',
    'Earl Grey', 'Jasmine Tea', 'Thai Iced Tea', 'Sencha', 'Genmaicha', 'Hojicha'
]

coffee_names = [
    'Turkish Coffee', 'Espresso', 'Cappuccino', 'Latte', 'Cold Brew', 'Irish Coffee',
    'Vietnamese Coffee', 'Affogato', 'Mocha', 'Americano'
]

smoothie_names = [
    'Mango Tango Smoothie', 'Berry Blast', 'Green Power Smoothie', 'Tropical Sunrise',
    'Strawberry Banana', 'Peach Mango', 'Dragon Fruit Delight'
]

juice_names = [
    'Fresh Orange Juice', 'Carrot Ginger Juice', 'Beetroot Apple', 'Watermelon Mint',
    'Pineapple Coconut', 'Green Detox Juice'
]

milkshake_names = [
    'Mango Lassi', 'Chocolate Dream', 'Strawberry Delight', 'Vanilla Bean',
    'Dates and Nuts Shake', 'Oreo Crush', 'Banana Caramel'
]

# Combine all names
all_names = soup_names + tea_names + coffee_names + smoothie_names + juice_names + milkshake_names
categories = (['Soup']*len(soup_names) + ['Tea']*len(tea_names) + ['Coffee']*len(coffee_names) + 
              ['Smoothie']*len(smoothie_names) + ['Juice']*len(juice_names) + ['Milkshake']*len(milkshake_names))
countries = ['Pakistan', 'India', 'Japan', 'China', 'Thailand', 'Italy', 'France', 'Morocco', 'Turkey', 'Mexico']

# Create 10,000 rows with real names
np.random.seed(42)
n = 10000

df = pd.DataFrame({
    'item_id': [f'ITEM_{i:05d}' for i in range(n)],
    'item_name': np.random.choice(all_names, n),
    'category': np.random.choice(categories, n),
    'country': np.random.choice(countries, n),
    'cuisine_origin': np.random.choice(['Pakistani', 'Indian', 'Japanese', 'Chinese', 'Thai', 'Italian', 'French', 'Moroccan', 'Turkish', 'Mexican'], n),
    'health_score': np.random.randint(50, 98, n),
    'price_pkr': np.random.randint(150, 1200, n),
    'calories_per_serving': np.random.randint(80, 550, n),
    'sugar_g_per_serving': np.random.randint(2, 35, n),
    'protein_g': np.random.randint(2, 30, n),
    'caffeine_mg': np.random.randint(0, 120, n),
    'preparation_time_minutes': np.random.randint(5, 75, n),
    'difficulty_level': np.random.choice(['Easy', 'Medium', 'Hard'], n, p=[0.5, 0.35, 0.15]),
    'contains_dairy': np.random.choice(['Yes', 'No'], n, p=[0.4, 0.6]),
    'contains_nuts': np.random.choice(['Yes', 'No'], n, p=[0.2, 0.8]),
    'contains_gluten': np.random.choice(['Yes', 'No'], n, p=[0.15, 0.85]),
    'flavor_notes': np.random.choice(['sweet, creamy', 'spicy, savory', 'fruity, fresh', 'earthy, rich', 'floral, light'], n),
    'sweetness_level': np.random.randint(3, 9, n),
    'spiciness_level': np.random.randint(1, 8, n)
})

# Save
df.to_csv('data/raw/nutrisip_dataset.csv', index=False)
print(f'✅ Created dataset with {len(df)} rows')
print(f'✅ Real recipe names included: {len(all_names)} unique items')
print('\\nSample items:')
print(df[['item_name', 'category', 'country', 'health_score', 'price_pkr']].head(10).to_string())
