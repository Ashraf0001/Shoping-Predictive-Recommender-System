"""Data loading module for reading and preparing raw data."""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
import requests
from io import StringIO


class DataLoader:
    """Loads and prepares data from various sources."""
    
    def __init__(self, data_dir: str = "data"):
        """
        Initialize the data loader.
        
        Args:
            data_dir: Base directory for data files
        """
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.raw_dir = self.data_dir / "raw"
        self.processed_dir = self.data_dir / "processed"
        self.external_dir = self.data_dir / "external"
        
        # Create directories
        for dir_path in [self.raw_dir, self.processed_dir, self.external_dir]:
            dir_path.mkdir(parents=True, exist_ok=True)
    
    def download_online_retail_dataset(self) -> pd.DataFrame:
        """
        Download the Online Retail dataset from UCI ML Repository.
        
        Returns:
            DataFrame with online retail transaction data
        """
        url = "https://archive.ics.uci.edu/ml/machine-learning-databases/00352/Online%20Retail.xlsx"
        file_path = self.external_dir / "online_retail.xlsx"
        
        if not file_path.exists():
            print("Downloading Online Retail dataset...")
            response = requests.get(url, timeout=30)
            file_path.write_bytes(response.content)
            print(f"Dataset downloaded to {file_path}")
        
        df = pd.read_excel(file_path)
        return df
    
    def load_online_retail_data(self) -> pd.DataFrame:
        """
        Load the Online Retail dataset.
        
        Returns:
            Cleaned DataFrame with transaction data
        """
        file_path = self.external_dir / "online_retail.xlsx"
        
        if not file_path.exists():
            df = self.download_online_retail_dataset()
        else:
            df = pd.read_excel(file_path)
        
        # Basic cleaning
        df = df.dropna(subset=['CustomerID'])
        df = df[df['Quantity'] > 0]
        df = df[df['UnitPrice'] > 0]
        
        # Convert InvoiceDate to datetime
        df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
        
        # Create total amount column
        df['TotalAmount'] = df['Quantity'] * df['UnitPrice']
        
        return df
    
    def generate_simulated_app_data(
        self,
        n_users: int = 10000,
        n_days: int = 90,
        base_date: Optional[datetime] = None
    ) -> Dict[str, pd.DataFrame]:
        """
        Generate simulated mobile app data (sessions, events, A/B tests).
        
        Args:
            n_users: Number of users to simulate
            n_days: Number of days to simulate
            base_date: Base date for simulation (defaults to 90 days ago)
            
        Returns:
            Dictionary with DataFrames for users, sessions, events, and A/B test assignments
        """
        if base_date is None:
            base_date = datetime.now() - timedelta(days=n_days)
        
        np.random.seed(42)
        
        # Generate users
        countries = ['US', 'UK', 'DE', 'FR', 'IT', 'ES', 'CH', 'AT']
        languages = ['en', 'de', 'fr', 'it', 'es']
        devices = ['iOS', 'Android']
        
        users_data = {
            'user_id': range(1, n_users + 1),
            'created_at': [
                base_date - timedelta(days=np.random.randint(0, n_days + 30))
                for _ in range(n_users)
            ],
            'country': np.random.choice(countries, n_users),
            'language': np.random.choice(languages, n_users),
            'device_type': np.random.choice(devices, n_users),
            'app_version': np.random.choice(['1.0', '1.1', '1.2', '2.0'], n_users, p=[0.1, 0.2, 0.3, 0.4])
        }
        users_df = pd.DataFrame(users_data)
        
        # Generate sessions
        sessions = []
        session_id = 1
        
        for user_id in range(1, n_users + 1):
            # Each user has 1-5 sessions per week on average
            n_sessions = np.random.poisson(3) * (n_days // 7)
            n_sessions = max(1, n_sessions)
            
            for _ in range(n_sessions):
                session_start = base_date + timedelta(
                    days=np.random.randint(0, n_days),
                    hours=np.random.randint(6, 23),
                    minutes=np.random.randint(0, 59)
                )
                duration = max(1, int(np.random.exponential(300)))  # Average 5 minutes, minimum 1 second
                session_end = session_start + timedelta(seconds=duration)
                
                sessions.append({
                    'session_id': session_id,
                    'user_id': user_id,
                    'session_start': session_start,
                    'session_end': session_end,
                    'session_duration_seconds': duration,
                    'items_viewed': np.random.poisson(5),
                    'recipes_viewed': np.random.poisson(2),
                    'deals_clicked': np.random.poisson(1)
                })
                session_id += 1
        
        sessions_df = pd.DataFrame(sessions)
        
        # Generate events
        events = []
        event_id = 1
        event_types = ['item_view', 'recipe_view', 'deal_click', 'list_add', 'purchase']
        
        for _, session in sessions_df.iterrows():
            user_id = session['user_id']
            session_id = session['session_id']
            session_start = session['session_start']
            
            # Generate events for this session
            n_events = session['items_viewed'] + session['recipes_viewed'] + session['deals_clicked']
            session_duration = max(1, session['session_duration_seconds'])  # Ensure at least 1 second
            
            for i in range(n_events):
                event_time = session_start + timedelta(seconds=np.random.randint(0, session_duration))
                event_type = np.random.choice(event_types, p=[0.4, 0.2, 0.15, 0.15, 0.1])
                
                events.append({
                    'event_id': event_id,
                    'user_id': user_id,
                    'session_id': session_id,
                    'event_type': event_type,
                    'event_timestamp': event_time,
                    'item_id': f"ITEM_{np.random.randint(1, 1000)}",
                    'category': np.random.choice(['Food', 'Beverages', 'Household', 'Personal Care', 'Other']),
                    'value': np.random.exponential(10) if event_type == 'purchase' else None
                })
                event_id += 1
        
        events_df = pd.DataFrame(events)
        
        # Generate A/B test assignments (recipe recommendation feature)
        ab_assignments = []
        test_users = np.random.choice(range(1, n_users + 1), size=int(n_users * 0.5), replace=False)
        
        for user_id in test_users:
            variant = np.random.choice(['control', 'treatment'], p=[0.5, 0.5])
            ab_assignments.append({
                'user_id': user_id,
                'test_name': 'recipe_recommendation_v2',
                'variant': variant,
                'assigned_at': base_date + timedelta(days=np.random.randint(0, n_days // 2))
            })
        
        ab_df = pd.DataFrame(ab_assignments)
        
        return {
            'users': users_df,
            'sessions': sessions_df,
            'events': events_df,
            'ab_test_assignments': ab_df
        }
    
    def save_data(self, data: Dict[str, pd.DataFrame], format: str = "parquet"):
        """
        Save data to files.
        
        Args:
            data: Dictionary of DataFrames
            format: File format ('parquet', 'csv', or 'json')
        """
        for name, df in data.items():
            if format == "parquet":
                file_path = self.raw_dir / f"{name}.parquet"
                df.to_parquet(file_path, index=False)
            elif format == "csv":
                file_path = self.raw_dir / f"{name}.csv"
                df.to_csv(file_path, index=False)
            elif format == "json":
                file_path = self.raw_dir / f"{name}.json"
                df.to_json(file_path, orient='records', date_format='iso')
            print(f"Saved {name} to {file_path}")

