"""Statistical analysis utilities for data exploration."""

import pandas as pd
import numpy as np
from scipy import stats
from typing import Dict, List, Optional
import matplotlib.pyplot as plt
import seaborn as sns


class StatisticalAnalyzer:
    """Provides statistical analysis utilities."""
    
    def __init__(self):
        """Initialize the statistical analyzer."""
        pass
    
    def descriptive_statistics(self, df: pd.DataFrame, columns: Optional[List[str]] = None) -> pd.DataFrame:
        """
        Calculate descriptive statistics for numeric columns.
        
        Args:
            df: DataFrame to analyze
            columns: Specific columns to analyze (None for all numeric)
            
        Returns:
            DataFrame with descriptive statistics
        """
        if columns is None:
            columns = df.select_dtypes(include=[np.number]).columns.tolist()
        
        stats_df = df[columns].describe()
        
        # Add additional statistics
        additional_stats = pd.DataFrame({
            col: {
                'skewness': stats.skew(df[col].dropna()),
                'kurtosis': stats.kurtosis(df[col].dropna()),
                'median': df[col].median(),
                'iqr': df[col].quantile(0.75) - df[col].quantile(0.25)
            }
            for col in columns
        }).T
        
        return pd.concat([stats_df, additional_stats])
    
    def correlation_analysis(self, df: pd.DataFrame, method: str = 'pearson') -> pd.DataFrame:
        """
        Calculate correlation matrix.
        
        Args:
            df: DataFrame to analyze
            method: Correlation method ('pearson', 'spearman', 'kendall')
            
        Returns:
            Correlation matrix DataFrame
        """
        numeric_df = df.select_dtypes(include=[np.number])
        return numeric_df.corr(method=method)
    
    def detect_outliers(self, df: pd.DataFrame, column: str, method: str = 'iqr') -> pd.Series:
        """
        Detect outliers in a column.
        
        Args:
            df: DataFrame to analyze
            column: Column name
            method: Method to use ('iqr' or 'zscore')
            
        Returns:
            Boolean Series indicating outliers
        """
        if method == 'iqr':
            Q1 = df[column].quantile(0.25)
            Q3 = df[column].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            return (df[column] < lower_bound) | (df[column] > upper_bound)
        elif method == 'zscore':
            z_scores = np.abs(stats.zscore(df[column].dropna()))
            return z_scores > 3
        else:
            raise ValueError(f"Unknown method: {method}")
    
    def normality_test(self, data: pd.Series, method: str = 'shapiro') -> Dict:
        """
        Test for normality of data distribution.
        
        Args:
            data: Data series to test
            method: Test method ('shapiro', 'normaltest', 'anderson')
            
        Returns:
            Dictionary with test results
        """
        data_clean = data.dropna()
        
        if len(data_clean) < 3:
            return {'error': 'Insufficient data for normality test'}
        
        if method == 'shapiro':
            if len(data_clean) > 5000:
                # Shapiro-Wilk is only reliable for n < 5000
                data_clean = data_clean.sample(5000)
            stat, p_value = stats.shapiro(data_clean)
        elif method == 'normaltest':
            stat, p_value = stats.normaltest(data_clean)
        elif method == 'anderson':
            result = stats.anderson(data_clean)
            return {
                'statistic': result.statistic,
                'critical_values': result.critical_values.tolist(),
                'significance_levels': result.significance_level.tolist()
            }
        else:
            raise ValueError(f"Unknown method: {method}")
        
        return {
            'statistic': stat,
            'p_value': p_value,
            'is_normal': p_value > 0.05
        }
    
    def trend_analysis(self, df: pd.DataFrame, date_col: str, value_col: str,
                      freq: str = 'D') -> pd.DataFrame:
        """
        Analyze trends over time.
        
        Args:
            df: DataFrame with time series data
            date_col: Column name for dates
            value_col: Column name for values
            freq: Frequency for resampling ('D', 'W', 'M')
            
        Returns:
            DataFrame with trend statistics
        """
        df_copy = df.copy()
        df_copy[date_col] = pd.to_datetime(df_copy[date_col])
        df_copy = df_copy.set_index(date_col)
        
        resampled = df_copy[value_col].resample(freq).agg(['mean', 'sum', 'count', 'std'])
        
        # Calculate trend (slope)
        x = np.arange(len(resampled))
        y = resampled['mean'].values
        slope, intercept = np.polyfit(x, y, 1)
        
        return {
            'resampled_data': resampled,
            'trend_slope': slope,
            'trend_intercept': intercept,
            'is_increasing': slope > 0
        }

