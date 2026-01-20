"""Visualization utilities for data analysis and reporting."""

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from typing import Optional, List, Dict
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots


class Visualizer:
    """Creates visualizations for data analysis."""
    
    def __init__(self, style: str = 'seaborn', palette: str = 'husl'):
        """
        Initialize the visualizer.
        
        Args:
            style: Matplotlib style
            palette: Color palette
        """
        plt.style.use(style)
        sns.set_palette(palette)
        self.figsize = (10, 6)
    
    def plot_time_series(self, df: pd.DataFrame, date_col: str, value_col: str,
                        group_col: Optional[str] = None, save_path: Optional[str] = None):
        """
        Plot time series data.
        
        Args:
            df: DataFrame with time series data
            date_col: Column name for dates
            value_col: Column name for values
            group_col: Optional column for grouping
            save_path: Optional path to save the plot
        """
        df_copy = df.copy()
        df_copy[date_col] = pd.to_datetime(df_copy[date_col])
        df_copy = df_copy.set_index(date_col)
        
        plt.figure(figsize=self.figsize)
        
        if group_col:
            for group in df_copy[group_col].unique():
                group_data = df_copy[df_copy[group_col] == group]
                plt.plot(group_data.index, group_data[value_col], label=group)
            plt.legend()
        else:
            plt.plot(df_copy.index, df_copy[value_col])
        
        plt.xlabel('Date')
        plt.ylabel(value_col)
        plt.title(f'Time Series: {value_col}')
        plt.xticks(rotation=45)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        plt.close()
    
    def plot_distribution(self, data: pd.Series, title: str = 'Distribution',
                         save_path: Optional[str] = None):
        """
        Plot distribution of data.
        
        Args:
            data: Data series
            title: Plot title
            save_path: Optional path to save the plot
        """
        plt.figure(figsize=self.figsize)
        plt.hist(data, bins=30, alpha=0.7, edgecolor='black')
        plt.xlabel('Value')
        plt.ylabel('Frequency')
        plt.title(title)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        plt.close()
    
    def plot_correlation_heatmap(self, df: pd.DataFrame, save_path: Optional[str] = None):
        """
        Plot correlation heatmap.
        
        Args:
            df: DataFrame with numeric columns
            save_path: Optional path to save the plot
        """
        numeric_df = df.select_dtypes(include=[np.number])
        corr_matrix = numeric_df.corr()
        
        plt.figure(figsize=(12, 10))
        sns.heatmap(corr_matrix, annot=True, fmt='.2f', cmap='coolwarm', center=0,
                   square=True, linewidths=0.5, cbar_kws={"shrink": 0.8})
        plt.title('Correlation Heatmap')
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        plt.close()
    
    def plot_feature_importance(self, importance_df: pd.DataFrame, top_n: int = 20,
                                save_path: Optional[str] = None):
        """
        Plot feature importance.
        
        Args:
            importance_df: DataFrame with 'feature' and 'importance' columns
            top_n: Number of top features to show
            save_path: Optional path to save the plot
        """
        top_features = importance_df.head(top_n)
        
        plt.figure(figsize=(10, 8))
        plt.barh(range(len(top_features)), top_features['importance'])
        plt.yticks(range(len(top_features)), top_features['feature'])
        plt.xlabel('Importance')
        plt.title(f'Top {top_n} Feature Importance')
        plt.gca().invert_yaxis()
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
        
        plt.close()
    
    def plot_interactive_dashboard(self, data: Dict, save_path: Optional[str] = None):
        """
        Create interactive dashboard with multiple plots.
        
        Args:
            data: Dictionary with plot data
            save_path: Optional path to save the HTML file
        """
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Time Series', 'Distribution', 'Correlation', 'Bar Chart'),
            specs=[[{"secondary_y": False}, {"secondary_y": False}],
                   [{"secondary_y": False}, {"secondary_y": False}]]
        )
        
        # Add plots based on data dictionary
        # This is a template - customize based on specific needs
        
        fig.update_layout(
            title_text="Data Analysis Dashboard",
            height=800,
            showlegend=True
        )
        
        if save_path:
            fig.write_html(save_path)
        
        return fig

