"""
Streamlit Dashboard for NutriSip - Complete interactive web dashboard
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import sys
import os

sys.path.append('.')

from src.data.loader import DataLoader
from src.models.hybrid_recommender import HybridRecommender
from src.models.health_scorer import HealthScorer
from src.features.flavor_extractor import FlavorExtractor

# Page configuration
st.set_page_config(
    page_title="NutriSip Dashboard",
    page_icon="🍜",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #2ecc71;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 1rem;
        color: white;
        text-align: center;
    }
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
    }
    .metric-label {
        font-size: 0.9rem;
        opacity: 0.9;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'recommender' not in st.session_state:
    st.session_state.recommender = None
if 'df' not in st.session_state:
    st.session_state.df = None
if 'health_scorer' not in st.session_state:
    st.session_state.health_scorer = HealthScorer()

@st.cache_data
def load_data():
    """Load and cache data"""
    loader = DataLoader()
    df = loader.load_dataset()
    return df

@st.cache_resource
def load_recommender(df):
    """Load and cache recommender"""
    recommender = HybridRecommender()
    recommender.fit(df)
    return recommender

def main():
    # Header
    st.markdown('<div class="main-header">🍜 NutriSip Dashboard</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Global Healthy Beverage & Soup Recommender System</div>', unsafe_allow_html=True)
    
    # Load data
    with st.spinner("Loading data..."):
        df = load_data()
        st.session_state.df = df
        
        if st.session_state.recommender is None:
            st.session_state.recommender = load_recommender(df)
    
    # Sidebar
    st.sidebar.header("🔍 Navigation")
    page = st.sidebar.radio(
        "Select Page",
        ["📊 Overview", "🍜 Explore Items", "🎯 Recommendations", "📈 Analytics", "⚙️ About"]
    )
    
    st.sidebar.markdown("---")
    st.sidebar.header("🎛️ Filters")
    
    # Global filters
    selected_categories = st.sidebar.multiselect(
        "Categories",
        options=df['category'].unique(),
        default=df['category'].unique()[:3]
    )
    
    min_health = st.sidebar.slider(
        "Min Health Score",
        min_value=0, max_value=100, value=50
    )
    
    max_price = st.sidebar.slider(
        "Max Price (PKR)",
        min_value=0, max_value=2000, value=1000
    )
    
    # Apply filters
    filtered_df = df.copy()
    if selected_categories:
        filtered_df = filtered_df[filtered_df['category'].isin(selected_categories)]
    filtered_df = filtered_df[filtered_df['health_score'] >= min_health]
    filtered_df = filtered_df[filtered_df['price_pkr'] <= max_price]
    
    # Page routing
    if page == "📊 Overview":
        overview_page(filtered_df, df)
    elif page == "🍜 Explore Items":
        explore_page(filtered_df)
    elif page == "🎯 Recommendations":
        recommendations_page(filtered_df)
    elif page == "📈 Analytics":
        analytics_page(filtered_df)
    elif page == "⚙️ About":
        about_page()

def overview_page(df, full_df):
    """Overview dashboard page"""
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Items", f"{len(df):,}")
    with col2:
        st.metric("Categories", df['category'].nunique())
    with col3:
        st.metric("Countries", df['country'].nunique())
    with col4:
        avg_health = df['health_score'].mean()
        st.metric("Avg Health Score", f"{avg_health:.1f}")
    
    st.markdown("---")
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Items by Category")
        category_counts = df['category'].value_counts()
        fig = px.bar(
            x=category_counts.values,
            y=category_counts.index,
            orientation='h',
            color=category_counts.values,
            color_continuous_scale='Viridis',
            title="Category Distribution"
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("🌍 Top Countries")
        country_counts = df['country'].value_counts().head(10)
        fig = px.pie(
            values=country_counts.values,
            names=country_counts.index,
            title="Geographic Distribution"
        )
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)
    
    # Health score distribution
    st.subheader("💚 Health Score Distribution")
    fig = px.histogram(
        df, x='health_score',
        nbins=20,
        color_discrete_sequence=['#2ecc71'],
        title="Health Score Distribution"
    )
    fig.add_vline(x=70, line_dash="dash", line_color="red", annotation_text="Healthy Threshold")
    fig.add_vline(x=50, line_dash="dash", line_color="orange", annotation_text="Average")
    st.plotly_chart(fig, use_container_width=True)
    
    # Price vs Health scatter
    st.subheader("💰 Price vs Health Score")
    fig = px.scatter(
        df.sample(min(1000, len(df))),
        x='price_pkr',
        y='health_score',
        color='category',
        hover_data=['item_name'],
        title="Price vs Health Score Relationship"
    )
    st.plotly_chart(fig, use_container_width=True)

def explore_page(df):
    """Explore items page"""
    
    st.subheader("🔍 Search and Filter Items")
    
    # Search bar
    search_term = st.text_input("Search by name or ingredient", placeholder="e.g., chicken, matcha, kahwa...")
    
    # Advanced filters
    with st.expander("Advanced Filters"):
        col1, col2, col3 = st.columns(3)
        
        with col1:
            cuisine_filter = st.multiselect("Cuisine", options=df['cuisine_origin'].unique())
        with col2:
            difficulty_filter = st.multiselect("Difficulty", options=df['difficulty_level'].unique())
        with col3:
            allergy_filters = st.multiselect("Allergy-Free", ['dairy_free', 'nut_free', 'gluten_free'])
    
    # Apply search
    if search_term:
        search_df = df[df['item_name'].str.contains(search_term, case=False) | 
                       df['ingredients_list'].str.contains(search_term, case=False)]
    else:
        search_df = df.copy()
    
    if cuisine_filter:
        search_df = search_df[search_df['cuisine_origin'].isin(cuisine_filter)]
    if difficulty_filter:
        search_df = search_df[search_df['difficulty_level'].isin(difficulty_filter)]
    if 'dairy_free' in allergy_filters:
        search_df = search_df[search_df['contains_dairy'] != 'Yes']
    if 'nut_free' in allergy_filters:
        search_df = search_df[search_df['contains_nuts'] != 'Yes']
    if 'gluten_free' in allergy_filters:
        search_df = search_df[search_df['contains_gluten'] != 'Yes']
    
    # Display results
    st.subheader(f"📋 Results ({len(search_df)} items)")
    
    # Pagination
    items_per_page = 12
    total_pages = max(1, (len(search_df) + items_per_page - 1) // items_per_page)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        page = st.number_input("Page", min_value=1, max_value=total_pages, value=1)
    
    start_idx = (page - 1) * items_per_page
    end_idx = min(start_idx + items_per_page, len(search_df))
    
    # Display items in grid
    display_df = search_df.iloc[start_idx:end_idx]
    
    cols = st.columns(3)
    for idx, (_, item) in enumerate(display_df.iterrows()):
        with cols[idx % 3]:
            with st.container():
                st.markdown(f"""
                <div style="border:1px solid #ddd; border-radius:10px; padding:1rem; margin-bottom:1rem">
                    <h4>{item['item_name']}</h4>
                    <p>📍 {item['country']} | {item['category']}</p>
                    <p>⭐ Health: {item['health_score']}/100</p>
                    <p>💰 PKR {item['price_pkr']}</p>
                    <p>⚠️ {', '.join([a for a in ['dairy', 'nuts', 'gluten'] if item.get(f'contains_{a}') == 'Yes']) or 'No allergens'}</p>
                </div>
                """, unsafe_allow_html=True)

def recommendations_page(df):
    """Recommendations page"""
    
    st.subheader("🎯 Get Personalized Recommendations")
    
    # User preferences form
    with st.form("recommendation_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            preferred_categories = st.multiselect(
                "Preferred Categories",
                options=df['category'].unique()
            )
            
            max_budget = st.number_input("Maximum Budget (PKR)", min_value=0, max_value=5000, value=500)
            
            preferred_cuisine = st.selectbox(
                "Preferred Cuisine",
                options=['Any'] + list(df['cuisine_origin'].unique())
            )
        
        with col2:
            allergies = st.multiselect(
                "Allergies (avoid these)",
                options=['dairy', 'nuts', 'gluten', 'soy', 'eggs']
            )
            
            min_health = st.slider("Minimum Health Score", 0, 100, 60)
            
            max_prep_time = st.slider("Max Preparation Time (minutes)", 5, 120, 30)
        
        submitted = st.form_submit_button("Get Recommendations")
    
    if submitted:
        with st.spinner("Finding the best recommendations for you..."):
            # Filter based on preferences
            rec_df = df.copy()
            
            if preferred_categories:
                rec_df = rec_df[rec_df['category'].isin(preferred_categories)]
            
            if max_budget:
                rec_df = rec_df[rec_df['price_pkr'] <= max_budget]
            
            if preferred_cuisine != 'Any':
                rec_df = rec_df[rec_df['cuisine_origin'] == preferred_cuisine]
            
            if allergies:
                for allergy in allergies:
                    col_name = f'contains_{allergy}'
                    if col_name in rec_df.columns:
                        rec_df = rec_df[rec_df[col_name] != 'Yes']
            
            rec_df = rec_df[rec_df['health_score'] >= min_health]
            rec_df = rec_df[rec_df['preparation_time_minutes'] <= max_prep_time]
            
            # Sort by health score
            rec_df = rec_df.nlargest(12, 'health_score')
            
            if len(rec_df) == 0:
                st.warning("No items match your criteria. Try relaxing some filters.")
            else:
                st.success(f"Found {len(rec_df)} recommendations for you!")
                
                # Display recommendations
                cols = st.columns(3)
                for idx, (_, item) in enumerate(rec_df.iterrows()):
                    with cols[idx % 3]:
                        st.markdown(f"""
                        <div style="border:1px solid #2ecc71; border-radius:10px; padding:1rem; margin-bottom:1rem; background-color:#f0fff4">
                            <h4>🌟 {item['item_name']}</h4>
                            <p>📍 {item['country']} | {item['category']}</p>
                            <p>⭐ Health Score: <b>{item['health_score']}</b>/100</p>
                            <p>💰 PKR {item['price_pkr']}</p>
                            <p>⏱️ {item['preparation_time_minutes']} min | 🎯 {item['difficulty_level']}</p>
                        </div>
                        """, unsafe_allow_html=True)

def analytics_page(df):
    """Analytics dashboard page"""
    
    st.subheader("📈 Data Analytics & Insights")
    
    tab1, tab2, tab3, tab4 = st.tabs(["Health Analysis", "Price Analysis", "Global Comparison", "Category Insights"])
    
    with tab1:
        st.markdown("### Health Score Analysis")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Health by category
            health_by_cat = df.groupby('category')['health_score'].mean().sort_values()
            fig = px.bar(
                x=health_by_cat.values,
                y=health_by_cat.index,
                orientation='h',
                color=health_by_cat.values,
                color_continuous_scale='RdYlGn',
                title="Average Health Score by Category"
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Health vs sugar
            fig = px.scatter(
                df.sample(min(500, len(df))),
                x='sugar_g_per_serving',
                y='health_score',
                color='category',
                title="Health Score vs Sugar Content",
                labels={'sugar_g_per_serving': 'Sugar (g)', 'health_score': 'Health Score'}
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with tab2:
        st.markdown("### Price Analysis")
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Price distribution by category
            fig = px.box(
                df,
                x='category',
                y='price_pkr',
                color='category',
                title="Price Distribution by Category"
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Average price by country (top 10)
            price_by_country = df.groupby('country')['price_pkr'].mean().sort_values(ascending=False).head(10)
            fig = px.bar(
                x=price_by_country.index,
                y=price_by_country.values,
                title="Average Price by Country (Top 10)",
                labels={'x': 'Country', 'y': 'Average Price (PKR)'}
            )
            st.plotly_chart(fig, use_container_width=True)
    
    with tab3:
        st.markdown("### Global Comparison")
        
        # Prepare data
        country_stats = df.groupby('country').agg({
            'health_score': 'mean',
            'price_pkr': 'mean',
            'item_id': 'count'
        }).rename(columns={'item_id': 'count'}).reset_index()
        
        country_stats = country_stats[country_stats['count'] >= 10].head(20)
        
        fig = px.scatter(
            country_stats,
            x='price_pkr',
            y='health_score',
            size='count',
            text='country',
            title="Global Comparison: Health Score vs Price",
            labels={'price_pkr': 'Average Price (PKR)', 'health_score': 'Average Health Score'}
        )
        fig.update_traces(textposition='top center')
        st.plotly_chart(fig, use_container_width=True)
    
    with tab4:
        st.markdown("### Category Deep Dive")
        
        selected_cat = st.selectbox("Select Category", df['category'].unique())
        
        cat_df = df[df['category'] == selected_cat]
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Top items in category
            top_items = cat_df.nlargest(10, 'health_score')[['item_name', 'health_score', 'price_pkr']]
            st.dataframe(top_items, use_container_width=True)
        
        with col2:
            # Flavor distribution
            if 'flavor_notes' in cat_df.columns:
                # Extract dominant flavors (simplified)
                flavors = cat_df['flavor_notes'].str.split(',', expand=True).stack().value_counts().head(10)
                fig = px.pie(values=flavors.values, names=flavors.index, title=f"Flavor Profile for {selected_cat}")
                st.plotly_chart(fig, use_container_width=True)

def about_page():
    """About page"""
    
    st.subheader("ℹ️ About NutriSip")
    
    st.markdown("""
    ### 🌍 Mission
    NutriSip helps people discover healthy beverages and soups from around the world, 
    personalized to their taste preferences, dietary restrictions, and health goals.
    
    ### 📊 Dataset
    - **80,000+ items** from 40+ countries
    - **400+ attributes** per item including nutrition, flavor, price, and allergens
    - Real recipes from Pakistan, India, Japan, China, Thailand, Europe, Middle East, Africa, and Americas
    
    ### 🧠 Technology
    - **Hybrid Recommender** combining content-based and collaborative filtering
    - **Health Scoring** based on nutritional content
    - **Allergy Filtering** with substitute recommendations
    - **Age-Appropriate** recommendations
    
    ### 👥 Team
    Built with passion for global cuisine and healthy living.
    
    ### 📞 Contact
    For questions or contributions, reach out to the development team.
    """)

if __name__ == "__main__":
    main()