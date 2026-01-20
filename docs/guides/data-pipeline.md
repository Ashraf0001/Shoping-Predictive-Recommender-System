# Data Pipeline Guide

This guide explains the data processing pipeline used in this project.

## Overview

The data pipeline consists of three main stages:

1. **Data Loading**: Fetch and load data from various sources
2. **Data Cleaning**: Clean and validate the data
3. **Feature Engineering**: Create ML-ready features

## Data Loading

### Online Retail Dataset

The project uses the UCI Online Retail dataset as a base:

```python
from shopping_app_ds.data_processing.data_loader import DataLoader

loader = DataLoader()
retail_df = loader.load_online_retail_data()
```

### Simulated App Data

Mobile app features are simulated to create realistic user behavior:

```python
app_data = loader.generate_simulated_app_data(
    n_users=10000,
    n_days=90
)
```

This generates:
- User profiles
- App sessions
- User events
- A/B test assignments

## Data Cleaning

Clean data using the `DataCleaner` class:

```python
from shopping_app_ds.data_processing.data_cleaner import DataCleaner

cleaner = DataCleaner()
cleaned_df = cleaner.clean_online_retail_data(retail_df)
```

Cleaning steps include:
- Removing missing values
- Handling outliers
- Data type conversions
- Validation checks

## Feature Engineering

Create features for machine learning:

```python
from shopping_app_ds.data_processing.feature_engineering import FeatureEngineer

engineer = FeatureEngineer()
user_features = engineer.create_user_features(
    users_df, sessions_df, events_df, transactions_df
)
```

Features include:
- User behavior metrics
- Session statistics
- Engagement scores
- Temporal features

## Database Storage

Data is stored in SQLite for easy querying:

```python
from shopping_app_ds.utils.database import DatabaseManager

db = DatabaseManager()
db.initialize_schema()
db.insert_dataframe('users', users_df)
```

## Next Steps

- Learn about [A/B Testing](ab-testing.md)
- Explore [ML Models](ml-models.md)

