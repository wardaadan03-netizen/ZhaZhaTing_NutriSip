"""
Charts Module - Create visualizations for data analysis
"""
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from typing import List, Optional, Tuple
from pathlib import Path
import plotly.express as px
import plotly.graph_objects as go
from loguru import logger

class ChartGenerator:
    """
    Generate various charts for data visualization
    """
    
    def __init__(self, output_dir: str = "data/processed/charts/"):
        """
        Initialize chart generator
        
        Args:
            output_dir: Directory to save charts
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.set_style()
    
    def set_style(self):
        """Set matplotlib style"""
        plt.style.use('seaborn-v0_8-darkgrid')
        sns.set_palette('viridis')
    
    def save_figure(self, fig, name: str):
        """Save figure to disk"""
        path = self.output_dir / f"{name}.png"
        fig.savefig(path, dpi=150, bbox_inches='tight')
        logger.debug(f"Saved chart: {path}")
        return str(path)
    
    def plot_category_distribution(self, df: pd.DataFrame, save: bool = True):
        """
        Plot distribution of items by category
        
        Args:
            df: DataFrame with 'category' column
            save: Whether to save the figure
        """
        fig, ax = plt.subplots(figsize=(10, 6))
        
        category_counts = df['category'].value_counts()
        bars = ax.bar(category_counts.index, category_counts.values, color='#2ecc71')
        ax.set_xlabel('Category')
        ax.set_ylabel('Count')
        ax.set_title('Items by Category', fontsize=14, fontweight='bold')
        
        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            ax.annotate(f'{int(height)}', xy=(bar.get_x() + bar.get_width()/2, height),
                       xytext=(0, 3), textcoords="offset points", ha='center', va='bottom')
        
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        if save:
            self.save_figure(fig, 'category_distribution')
        
        plt.show()
        return fig
    
    def plot_health_distribution(self, df: pd.DataFrame, save: bool = True):
        """
        Plot health score distribution
        
        Args:
            df: DataFrame with 'health_score' column
            save: Whether to save the figure
        """
        fig, ax = plt.subplots(figsize=(10, 6))
        
        ax.hist(df['health_score'].dropna(), bins=30, edgecolor='black', color='#3498db', alpha=0.7)
        ax.axvline(df['health_score'].mean(), color='red', linestyle='--', 
                  label=f"Mean: {df['health_score'].mean():.1f}")
        ax.axvline(df['health_score'].median(), color='blue', linestyle='--', 
                  label=f"Median: {df['health_score'].median():.1f}")
        
        ax.set_xlabel('Health Score')
        ax.set_ylabel('Frequency')
        ax.set_title('Health Score Distribution', fontsize=14, fontweight='bold')
        ax.legend()
        
        plt.tight_layout()
        
        if save:
            self.save_figure(fig, 'health_distribution')
        
        plt.show()
        return fig
    
    def plot_price_vs_health(self, df: pd.DataFrame, save: bool = True):
        """
        Scatter plot of price vs health score
        
        Args:
            df: DataFrame with 'price_pkr' and 'health_score' columns
            save: Whether to save the figure
        """
        fig, ax = plt.subplots(figsize=(10, 8))
        
        scatter = ax.scatter(df['price_pkr'], df['health_score'], 
                           c=df['health_score'], cmap='RdYlGn', alpha=0.6, s=30)
        
        ax.set_xlabel('Price (PKR)')
        ax.set_ylabel('Health Score')
        ax.set_title('Price vs Health Score', fontsize=14, fontweight='bold')
        plt.colorbar(scatter, label='Health Score')
        
        plt.tight_layout()
        
        if save:
            self.save_figure(fig, 'price_vs_health')
        
        plt.show()
        return fig
    
    def plot_health_by_category(self, df: pd.DataFrame, save: bool = True):
        """
        Box plot of health scores by category
        
        Args:
            df: DataFrame with 'category' and 'health_score' columns
            save: Whether to save the figure
        """
        fig, ax = plt.subplots(figsize=(12, 6))
        
        category_order = df.groupby('category')['health_score'].median().sort_values(ascending=False).index
        sns.boxplot(data=df, x='category', y='health_score', order=category_order, ax=ax, palette='viridis')
        
        ax.set_xlabel('Category')
        ax.set_ylabel('Health Score')
        ax.set_title('Health Score Distribution by Category', fontsize=14, fontweight='bold')
        plt.xticks(rotation=45)
        
        plt.tight_layout()
        
        if save:
            self.save_figure(fig, 'health_by_category')
        
        plt.show()
        return fig
    
    def plot_correlation_heatmap(self, df: pd.DataFrame, columns: List[str], save: bool = True):
        """
        Plot correlation heatmap
        
        Args:
            df: DataFrame
            columns: Columns to include in correlation
            save: Whether to save the figure
        """
        corr_matrix = df[columns].corr()
        
        fig, ax = plt.subplots(figsize=(10, 8))
        sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', center=0, fmt='.2f', ax=ax)
        ax.set_title('Correlation Matrix', fontsize=14, fontweight='bold')
        
        plt.tight_layout()
        
        if save:
            self.save_figure(fig, 'correlation_heatmap')
        
        plt.show()
        return fig
    
    def plot_top_countries(self, df: pd.DataFrame, top_n: int = 10, save: bool = True):
        """
        Plot top countries by item count
        
        Args:
            df: DataFrame with 'country' column
            top_n: Number of top countries to show
            save: Whether to save the figure
        """
        country_counts = df['country'].value_counts().head(top_n)
        
        fig, ax = plt.subplots(figsize=(12, 6))
        bars = ax.barh(range(len(country_counts)), country_counts.values, color='#e74c3c')
        ax.set_yticks(range(len(country_counts)))
        ax.set_yticklabels(country_counts.index)
        ax.set_xlabel('Number of Items')
        ax.set_title(f'Top {top_n} Countries by Item Count', fontsize=14, fontweight='bold')
        
        # Add value labels
        for i, bar in enumerate(bars):
            ax.annotate(f'{int(bar.get_width())}', xy=(bar.get_width(), bar.get_y() + bar.get_height()/2),
                       xytext=(3, 0), textcoords="offset points", ha='left', va='center')
        
        plt.tight_layout()
        
        if save:
            self.save_figure(fig, 'top_countries')
        
        plt.show()
        return fig
    
    def plot_difficulty_distribution(self, df: pd.DataFrame, save: bool = True):
        """
        Plot distribution of difficulty levels
        
        Args:
            df: DataFrame with 'difficulty_level' column
            save: Whether to save the figure
        """
        fig, ax = plt.subplots(figsize=(8, 6))
        
        difficulty_counts = df['difficulty_level'].value_counts()
        colors = ['#2ecc71', '#f39c12', '#e74c3c']
        wedges, texts, autotexts = ax.pie(difficulty_counts.values, labels=difficulty_counts.index,
                                          autopct='%1.1f%%', colors=colors, startangle=90)
        ax.set_title('Difficulty Level Distribution', fontsize=14, fontweight='bold')
        
        plt.tight_layout()
        
        if save:
            self.save_figure(fig, 'difficulty_distribution')
        
        plt.show()
        return fig
    
    def create_dashboard(self, df: pd.DataFrame, output_file: str = "dashboard.html"):
        """
        Create interactive Plotly dashboard
        
        Args:
            df: DataFrame
            output_file: Output HTML file name
        """
        # Create subplots
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Category Distribution', 'Health Score Distribution',
                           'Price vs Health Score', 'Top Countries'),
            specs=[[{'type': 'bar'}, {'type': 'histogram'}],
                   [{'type': 'scatter'}, {'type': 'bar'}]]
        )
        
        # Category distribution
        category_counts = df['category'].value_counts()
        fig.add_trace(go.Bar(x=category_counts.index, y=category_counts.values, name='Categories'), row=1, col=1)
        
        # Health score distribution
        fig.add_trace(go.Histogram(x=df['health_score'], nbinsx=30, name='Health Score'), row=1, col=2)
        
        # Price vs Health scatter
        fig.add_trace(go.Scatter(x=df['price_pkr'], y=df['health_score'], mode='markers',
                                marker=dict(size=5, color=df['health_score'], colorscale='Viridis'),
                                name='Price vs Health'), row=2, col=1)
        
        # Top countries
        country_counts = df['country'].value_counts().head(10)
        fig.add_trace(go.Bar(x=country_counts.values, y=country_counts.index, orientation='h', name='Countries'), row=2, col=2)
        
        fig.update_layout(height=800, width=1200, title_text="NutriSip Dashboard")
        fig.update_xaxes(title_text="Category", row=1, col=1)
        fig.update_yaxes(title_text="Count", row=1, col=1)
        fig.update_xaxes(title_text="Health Score", row=1, col=2)
        fig.update_yaxes(title_text="Frequency", row=1, col=2)
        fig.update_xaxes(title_text="Price (PKR)", row=2, col=1)
        fig.update_yaxes(title_text="Health Score", row=2, col=1)
        
        # Save
        output_path = self.output_dir / output_file
        fig.write_html(output_path)
        logger.info(f"Dashboard saved to {output_path}")
        
        return fig


if __name__ == "__main__":
    from src.data.loader import DataLoader
    
    loader = DataLoader()
    df = loader.load_dataset(sample_size=1000)
    
    chart_gen = ChartGenerator()
    chart_gen.plot_category_distribution(df)
    chart_gen.plot_health_distribution(df)
    chart_gen.plot_price_vs_health(df)
    print("Charts generated successfully")