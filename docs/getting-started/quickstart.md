# Quick Start Guide

Get started with the Shopping App Data Science project in minutes!

## Basic Usage

### 1. Load Data from Database

```python
from shopping_app_ds.utils.database import DatabaseManager

# Connect to database
db = DatabaseManager()
db.connect()

# Load data
users_df = db.execute_query("SELECT * FROM users")
sessions_df = db.execute_query("SELECT * FROM app_sessions")
```

### 2. Perform A/B Testing Analysis

```python
from shopping_app_ds.analysis.ab_testing import ABTestAnalyzer

# Initialize analyzer
analyzer = ABTestAnalyzer(alpha=0.05)

# Analyze test results
results = analyzer.analyze_test(
    df, 
    group_col='variant', 
    metric_col='engagement_score',
    is_binary=False
)

print(f"P-value: {results['t_test']['p_value']}")
print(f"Significant: {results['t_test']['is_significant']}")
```

### 3. Train Purchase Prediction Model

```python
from shopping_app_ds.models.purchase_predictor import PurchasePredictor

# Initialize model
predictor = PurchasePredictor(model_type='random_forest')

# Prepare features
X, y = predictor.prepare_features(df, target_col='will_purchase')

# Train model
results = predictor.train(X, y, test_size=0.2)

print(f"Test Accuracy: {results['test_accuracy']:.4f}")
print(f"Test ROC-AUC: {results['test_roc_auc']:.4f}")
```

### 4. Generate Recommendations

```python
from shopping_app_ds.models.recommendation_engine import RecommendationEngine

# Initialize engine
engine = RecommendationEngine(method='collaborative')
engine.fit_collaborative(transactions_df)

# Get recommendations
recommendations = engine.recommend(user_id=123, n_recommendations=10)
```

## Running the Notebooks

1. Start Jupyter:
   ```bash
   uv run jupyter lab
   ```

2. Open `notebooks/01_data_exploration.ipynb`

3. Run all cells to see the complete workflow

## Example Workflow

See the [Usage Examples](../examples/usage-examples.md) for more detailed examples.

