"""Feature engineering module for creating ML-ready features."""

import pandas as pd
import numpy as np
from typing import List, Optional
from datetime import datetime, timedelta


class FeatureEngineer:
    """Creates features for machine learning models."""
    
    def __init__(self):
        """Initialize the feature engineer."""
        pass
    
    def create_user_features(self, users_df: pd.DataFrame, sessions_df: pd.DataFrame, 
                            events_df: pd.DataFrame, transactions_df: Optional[pd.DataFrame] = None) -> pd.DataFrame:
        """
        Create user-level features.
        
        Args:
            users_df: User data
            sessions_df: Session data
            events_df: Event data
            transactions_df: Optional transaction data
            
        Returns:
            DataFrame with user features
        """
        features = users_df.copy()
        
        # Session-based features
        session_features = sessions_df.groupby('user_id').agg({
            'session_id': 'count',
            'session_duration_seconds': ['mean', 'sum', 'std'],
            'items_viewed': ['mean', 'sum'],
            'recipes_viewed': ['mean', 'sum'],
            'deals_clicked': ['mean', 'sum']
        }).reset_index()
        
        session_features.columns = ['user_id'] + [
            f"session_{col[0]}_{col[1]}" if col[1] else f"session_{col[0]}"
            for col in session_features.columns[1:]
        ]
        
        features = features.merge(session_features, on='user_id', how='left')
        
        # Event-based features
        event_features = events_df.groupby('user_id').agg({
            'event_id': 'count',
            'event_type': lambda x: x.value_counts().to_dict(),
            'value': ['sum', 'mean'] if 'value' in events_df.columns else []
        }).reset_index()
        
        if 'event_id' in event_features.columns:
            event_features = event_features.rename(columns={'event_id': 'total_events'})
        
        # Extract event type counts
        event_type_counts = events_df.groupby(['user_id', 'event_type']).size().unstack(fill_value=0)
        event_type_counts.columns = [f"event_{col}_count" for col in event_type_counts.columns]
        event_type_counts = event_type_counts.reset_index()
        
        features = features.merge(event_type_counts, on='user_id', how='left')
        
        # Transaction-based features (if available)
        if transactions_df is not None and not transactions_df.empty:
            trans_features = transactions_df.groupby('user_id').agg({
                'transaction_id': 'count',
                'total_amount': ['sum', 'mean', 'max'],
                'item_count': 'sum'
            }).reset_index()
            
            trans_features.columns = ['user_id'] + [
                f"trans_{col[0]}_{col[1]}" if col[1] else f"trans_{col[0]}"
                for col in trans_features.columns[1:]
            ]
            
            features = features.merge(trans_features, on='user_id', how='left')
        
        # Time-based features
        if 'created_at' in features.columns:
            features['days_since_signup'] = (
                datetime.now() - pd.to_datetime(features['created_at'])
            ).dt.days
        
        # Fill NaN values
        numeric_cols = features.select_dtypes(include=[np.number]).columns
        features[numeric_cols] = features[numeric_cols].fillna(0)
        
        return features
    
    def create_session_features(self, sessions_df: pd.DataFrame, events_df: pd.DataFrame) -> pd.DataFrame:
        """
        Create session-level features.
        
        Args:
            sessions_df: Session data
            events_df: Event data
            
        Returns:
            DataFrame with session features
        """
        features = sessions_df.copy()
        
        # Time-based features
        if 'session_start' in features.columns:
            features['session_hour'] = pd.to_datetime(features['session_start']).dt.hour
            features['session_day_of_week'] = pd.to_datetime(features['session_start']).dt.dayofweek
            features['session_is_weekend'] = features['session_day_of_week'].isin([5, 6]).astype(int)
        
        # Event aggregation per session
        session_events = events_df.groupby('session_id').agg({
            'event_id': 'count',
            'event_type': lambda x: x.value_counts().to_dict()
        }).reset_index()
        
        session_events = session_events.rename(columns={'event_id': 'event_count'})
        
        # Event type counts per session
        event_type_counts = events_df.groupby(['session_id', 'event_type']).size().unstack(fill_value=0)
        event_type_counts.columns = [f"session_{col}_count" for col in event_type_counts.columns]
        event_type_counts = event_type_counts.reset_index()
        
        features = features.merge(event_type_counts, on='session_id', how='left')
        
        # Fill NaN values
        numeric_cols = features.select_dtypes(include=[np.number]).columns
        features[numeric_cols] = features[numeric_cols].fillna(0)
        
        return features
    
    def create_temporal_features(self, df: pd.DataFrame, date_column: str) -> pd.DataFrame:
        """
        Create temporal features from a date column.
        
        Args:
            df: DataFrame with date column
            date_column: Name of the date column
            
        Returns:
            DataFrame with added temporal features
        """
        features = df.copy()
        dates = pd.to_datetime(features[date_column])
        
        features[f'{date_column}_year'] = dates.dt.year
        features[f'{date_column}_month'] = dates.dt.month
        features[f'{date_column}_day'] = dates.dt.day
        features[f'{date_column}_dayofweek'] = dates.dt.dayofweek
        features[f'{date_column}_hour'] = dates.dt.hour
        features[f'{date_column}_is_weekend'] = dates.dt.dayofweek.isin([5, 6]).astype(int)
        features[f'{date_column}_is_weekday'] = (~dates.dt.dayofweek.isin([5, 6])).astype(int)
        
        # Cyclical encoding for periodic features
        features[f'{date_column}_month_sin'] = np.sin(2 * np.pi * dates.dt.month / 12)
        features[f'{date_column}_month_cos'] = np.cos(2 * np.pi * dates.dt.month / 12)
        features[f'{date_column}_dayofweek_sin'] = np.sin(2 * np.pi * dates.dt.dayofweek / 7)
        features[f'{date_column}_dayofweek_cos'] = np.cos(2 * np.pi * dates.dt.dayofweek / 7)
        features[f'{date_column}_hour_sin'] = np.sin(2 * np.pi * dates.dt.hour / 24)
        features[f'{date_column}_hour_cos'] = np.cos(2 * np.pi * dates.dt.hour / 24)
        
        return features
    
    def create_engagement_features(self, events_df: pd.DataFrame, window_days: int = 7) -> pd.DataFrame:
        """
        Create engagement features based on recent activity.
        
        Args:
            events_df: Event data
            window_days: Number of days to look back for engagement
            
        Returns:
            DataFrame with engagement features per user
        """
        events_df = events_df.copy()
        events_df['event_timestamp'] = pd.to_datetime(events_df['event_timestamp'])
        
        cutoff_date = events_df['event_timestamp'].max() - timedelta(days=window_days)
        recent_events = events_df[events_df['event_timestamp'] >= cutoff_date]
        
        engagement = recent_events.groupby('user_id').agg({
            'event_id': 'count',
            'event_type': lambda x: x.nunique()
        }).reset_index()
        
        engagement.columns = ['user_id', 'recent_event_count', 'recent_event_type_count']
        
        # Calculate engagement score (weighted by recency)
        events_df['days_ago'] = (events_df['event_timestamp'].max() - events_df['event_timestamp']).dt.days
        events_df['recency_weight'] = np.exp(-events_df['days_ago'] / window_days)
        
        engagement_score = events_df.groupby('user_id')['recency_weight'].sum().reset_index()
        engagement_score.columns = ['user_id', 'engagement_score']
        
        engagement = engagement.merge(engagement_score, on='user_id', how='left')
        
        return engagement

