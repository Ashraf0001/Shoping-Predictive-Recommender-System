"""Data cleaning module for preprocessing raw data."""

import pandas as pd
import numpy as np
from typing import Optional, List
from datetime import datetime


class DataCleaner:
    """Cleans and preprocesses raw data."""
    
    def __init__(self):
        """Initialize the data cleaner."""
        pass
    
    def clean_online_retail_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean the Online Retail dataset.
        
        Args:
            df: Raw Online Retail DataFrame
            
        Returns:
            Cleaned DataFrame
        """
        df = df.copy()
        
        # Remove rows with missing critical fields
        df = df.dropna(subset=['InvoiceNo', 'StockCode', 'Description', 'CustomerID'])
        
        # Remove cancelled orders (InvoiceNo starting with 'C')
        df = df[~df['InvoiceNo'].astype(str).str.startswith('C')]
        
        # Remove negative quantities and prices
        df = df[df['Quantity'] > 0]
        df = df[df['UnitPrice'] > 0]
        
        # Remove outliers (very high quantities or prices)
        q99_quantity = df['Quantity'].quantile(0.99)
        q99_price = df['UnitPrice'].quantile(0.99)
        df = df[(df['Quantity'] <= q99_quantity) & (df['UnitPrice'] <= q99_price)]
        
        # Ensure InvoiceDate is datetime
        df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
        
        # Calculate total amount
        df['TotalAmount'] = df['Quantity'] * df['UnitPrice']
        
        # Add derived columns
        df['Year'] = df['InvoiceDate'].dt.year
        df['Month'] = df['InvoiceDate'].dt.month
        df['DayOfWeek'] = df['InvoiceDate'].dt.dayofweek
        df['Hour'] = df['InvoiceDate'].dt.hour
        
        return df
    
    def clean_user_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean user data.
        
        Args:
            df: Raw user DataFrame
            
        Returns:
            Cleaned DataFrame
        """
        df = df.copy()
        
        # Ensure created_at is datetime
        if 'created_at' in df.columns:
            df['created_at'] = pd.to_datetime(df['created_at'])
        
        # Remove duplicate user_ids
        df = df.drop_duplicates(subset=['user_id'], keep='first')
        
        # Fill missing values
        if 'country' in df.columns:
            df['country'] = df['country'].fillna('Unknown')
        if 'language' in df.columns:
            df['language'] = df['language'].fillna('en')
        if 'device_type' in df.columns:
            df['device_type'] = df['device_type'].fillna('Unknown')
        
        return df
    
    def clean_session_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean session data.
        
        Args:
            df: Raw session DataFrame
            
        Returns:
            Cleaned DataFrame
        """
        df = df.copy()
        
        # Ensure timestamps are datetime
        for col in ['session_start', 'session_end']:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col])
        
        # Calculate duration if missing
        if 'session_duration_seconds' in df.columns:
            mask = df['session_duration_seconds'].isna()
            if mask.any():
                df.loc[mask, 'session_duration_seconds'] = (
                    df.loc[mask, 'session_end'] - df.loc[mask, 'session_start']
                ).dt.total_seconds()
        
        # Remove sessions with negative or zero duration
        if 'session_duration_seconds' in df.columns:
            df = df[df['session_duration_seconds'] > 0]
        
        # Remove sessions longer than 24 hours (likely data errors)
        if 'session_duration_seconds' in df.columns:
            df = df[df['session_duration_seconds'] <= 86400]
        
        # Ensure non-negative counts
        for col in ['items_viewed', 'recipes_viewed', 'deals_clicked']:
            if col in df.columns:
                df[col] = df[col].clip(lower=0)
        
        return df
    
    def clean_event_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean event data.
        
        Args:
            df: Raw event DataFrame
            
        Returns:
            Cleaned DataFrame
        """
        df = df.copy()
        
        # Ensure event_timestamp is datetime
        if 'event_timestamp' in df.columns:
            df['event_timestamp'] = pd.to_datetime(df['event_timestamp'])
        
        # Remove events with invalid timestamps
        if 'event_timestamp' in df.columns:
            df = df[df['event_timestamp'].notna()]
        
        # Ensure event_type is valid
        valid_event_types = ['item_view', 'recipe_view', 'deal_click', 'list_add', 'purchase']
        if 'event_type' in df.columns:
            df = df[df['event_type'].isin(valid_event_types)]
        
        # Clean value column
        if 'value' in df.columns:
            df['value'] = pd.to_numeric(df['value'], errors='coerce')
            df['value'] = df['value'].clip(lower=0)
        
        return df
    
    def remove_duplicates(self, df: pd.DataFrame, subset: Optional[List[str]] = None) -> pd.DataFrame:
        """
        Remove duplicate rows.
        
        Args:
            df: DataFrame to clean
            subset: Columns to consider for duplicates
            
        Returns:
            DataFrame without duplicates
        """
        if subset is None:
            return df.drop_duplicates()
        return df.drop_duplicates(subset=subset)
    
    def handle_missing_values(
        self,
        df: pd.DataFrame,
        strategy: str = "drop",
        columns: Optional[List[str]] = None
    ) -> pd.DataFrame:
        """
        Handle missing values in DataFrame.
        
        Args:
            df: DataFrame to clean
            strategy: Strategy to use ('drop', 'fill_mean', 'fill_median', 'fill_mode', 'fill_zero')
            columns: Specific columns to handle (None for all)
            
        Returns:
            DataFrame with handled missing values
        """
        df = df.copy()
        
        if columns is None:
            columns = df.columns.tolist()
        
        for col in columns:
            if col not in df.columns:
                continue
            
            if df[col].isna().any():
                if strategy == "drop":
                    df = df.dropna(subset=[col])
                elif strategy == "fill_mean" and df[col].dtype in ['int64', 'float64']:
                    df[col] = df[col].fillna(df[col].mean())
                elif strategy == "fill_median" and df[col].dtype in ['int64', 'float64']:
                    df[col] = df[col].fillna(df[col].median())
                elif strategy == "fill_mode":
                    df[col] = df[col].fillna(df[col].mode()[0] if not df[col].mode().empty else None)
                elif strategy == "fill_zero":
                    df[col] = df[col].fillna(0)
        
        return df

