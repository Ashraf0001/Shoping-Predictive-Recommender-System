"""Script to generate and load data into the database."""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from shopping_app_ds.data_processing.data_loader import DataLoader
from shopping_app_ds.data_processing.data_cleaner import DataCleaner
from shopping_app_ds.utils.database import DatabaseManager


def main():
    """Generate and load data into the database."""
    print("Initializing data loader...")
    loader = DataLoader()
    cleaner = DataCleaner()
    
    print("Loading Online Retail dataset...")
    retail_df = loader.load_online_retail_data()
    retail_df = cleaner.clean_online_retail_data(retail_df)
    
    print("Generating simulated app data...")
    app_data = loader.generate_simulated_app_data(n_users=10000, n_days=90)
    
    print("Initializing database...")
    db = DatabaseManager()
    db.initialize_schema()
    
    print("Loading data into database...")
    # Load users
    db.insert_dataframe('users', app_data['users'])
    print(f"Loaded {len(app_data['users'])} users")
    
    # Load sessions
    db.insert_dataframe('app_sessions', app_data['sessions'])
    print(f"Loaded {len(app_data['sessions'])} sessions")
    
    # Load events
    db.insert_dataframe('user_events', app_data['events'])
    print(f"Loaded {len(app_data['events'])} events")
    
    # Load A/B test assignments
    db.insert_dataframe('ab_test_assignments', app_data['ab_test_assignments'])
    print(f"Loaded {len(app_data['ab_test_assignments'])} A/B test assignments")
    
    # Create transactions from retail data
    transactions = retail_df.groupby(['InvoiceNo', 'CustomerID', 'InvoiceDate']).agg({
        'TotalAmount': 'sum',
        'Quantity': 'sum',
        'Description': 'first'  # For category
    }).reset_index()
    
    transactions = transactions.rename(columns={
        'InvoiceNo': 'transaction_id',
        'CustomerID': 'user_id',
        'InvoiceDate': 'transaction_timestamp',
        'TotalAmount': 'total_amount',
        'Quantity': 'item_count'
    })
    
    # Map to our user IDs (sample mapping)
    unique_customers = transactions['user_id'].unique()
    user_mapping = dict(zip(unique_customers, range(1, len(unique_customers) + 1)))
    transactions['user_id'] = transactions['user_id'].map(user_mapping)
    transactions['category'] = 'General'
    
    db.insert_dataframe('transactions', transactions[['user_id', 'transaction_timestamp', 
                                                      'total_amount', 'item_count', 'category']])
    print(f"Loaded {len(transactions)} transactions")
    
    db.close()
    print("Data generation complete!")


if __name__ == "__main__":
    main()

