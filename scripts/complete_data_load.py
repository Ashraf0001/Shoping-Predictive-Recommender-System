"""Complete data loading script - loads remaining tables."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from shopping_app_ds.utils.database import DatabaseManager
from shopping_app_ds.data_processing.data_loader import DataLoader
from shopping_app_ds.data_processing.data_cleaner import DataCleaner

def main():
    print("=" * 60)
    print("COMPLETING DATA LOADING")
    print("=" * 60)
    
    db = DatabaseManager()
    db.connect()
    
    # Check current state
    print("\nCurrent database state:")
    tables = ['users', 'app_sessions', 'user_events', 'ab_test_assignments', 'transactions']
    for table in tables:
        count = db.execute_query(f'SELECT COUNT(*) as count FROM {table}')['count'].iloc[0]
        print(f"  {table}: {count:,} rows")
    
    # Load events and A/B test assignments from existing sessions
    events_count = db.execute_query('SELECT COUNT(*) as count FROM user_events')['count'].iloc[0]
    ab_count = db.execute_query('SELECT COUNT(*) as count FROM ab_test_assignments')['count'].iloc[0]
    
    if events_count == 0 or ab_count == 0:
        print("\nGenerating events and A/B test data...")
        loader = DataLoader()
        
        # Get existing users
        users_df = db.execute_query("SELECT user_id FROM users")
        n_users = len(users_df)
        
        # Generate app data (will reuse existing users)
        app_data = loader.generate_simulated_app_data(n_users=n_users, n_days=90)
        
        if events_count == 0:
            print(f"Loading {len(app_data['events']):,} events...")
            db.insert_dataframe('user_events', app_data['events'])
            print("✓ Events loaded")
        
        if ab_count == 0:
            print(f"Loading {len(app_data['ab_test_assignments']):,} A/B test assignments...")
            db.insert_dataframe('ab_test_assignments', app_data['ab_test_assignments'])
            print("✓ A/B test assignments loaded")
    
    # Load transactions
    trans_count = db.execute_query('SELECT COUNT(*) as count FROM transactions')['count'].iloc[0]
    if trans_count == 0:
        print("\nLoading transactions from Online Retail dataset...")
        loader = DataLoader()
        cleaner = DataCleaner()
        
        retail_df = loader.load_online_retail_data()
        retail_df = cleaner.clean_online_retail_data(retail_df)
        
        transactions = retail_df.groupby(['InvoiceNo', 'CustomerID', 'InvoiceDate']).agg({
            'TotalAmount': 'sum',
            'Quantity': 'sum',
            'Description': 'first'
        }).reset_index()
        
        transactions = transactions.rename(columns={
            'InvoiceNo': 'transaction_id',
            'CustomerID': 'user_id',
            'InvoiceDate': 'transaction_timestamp',
            'TotalAmount': 'total_amount',
            'Quantity': 'item_count'
        })
        
        # Map to existing user IDs
        users_df = db.execute_query("SELECT user_id FROM users")
        unique_customers = transactions['user_id'].unique()[:len(users_df)]
        user_mapping = dict(zip(unique_customers, range(1, len(unique_customers) + 1)))
        transactions = transactions[transactions['user_id'].isin(unique_customers)]
        transactions['user_id'] = transactions['user_id'].map(user_mapping)
        transactions['category'] = 'General'
        
        db.insert_dataframe('transactions', transactions[['user_id', 'transaction_timestamp', 
                                                          'total_amount', 'item_count', 'category']])
        print(f"✓ Loaded {len(transactions):,} transactions")
    
    # Final status
    print("\n" + "=" * 60)
    print("FINAL DATABASE STATE")
    print("=" * 60)
    for table in tables:
        count = db.execute_query(f'SELECT COUNT(*) as count FROM {table}')['count'].iloc[0]
        status = '✓' if count > 0 else '✗'
        print(f"{status} {table:25s}: {count:>10,} rows")
    
    db.close()
    print("\n✓ Data loading complete!")

if __name__ == "__main__":
    main()

