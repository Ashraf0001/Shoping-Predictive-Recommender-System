# Usage Examples

Complete examples demonstrating how to use the project.

## Complete Workflow Example

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path().absolute().parent / "src"))

from shopping_app_ds.utils.database import DatabaseManager
from shopping_app_ds.data_processing.feature_engineering import FeatureEngineer
from shopping_app_ds.analysis.ab_testing import ABTestAnalyzer
from shopping_app_ds.models.purchase_predictor import PurchasePredictor

# 1. Load data
db = DatabaseManager()
users_df = db.execute_query("SELECT * FROM users")
sessions_df = db.execute_query("SELECT * FROM app_sessions")
events_df = db.execute_query("SELECT * FROM user_events")
ab_test_df = db.execute_query("SELECT * FROM ab_test_assignments")

# 2. Feature engineering
engineer = FeatureEngineer()
user_features = engineer.create_user_features(
    users_df, sessions_df, events_df
)

# 3. A/B testing
ab_analysis_df = user_features.merge(ab_test_df, on='user_id')
ab_analysis_df['engagement'] = ab_analysis_df['total_events'] / ab_analysis_df['session_session_id_count']

analyzer = ABTestAnalyzer()
results = analyzer.analyze_test(
    ab_analysis_df,
    group_col='variant',
    metric_col='engagement',
    is_binary=False
)

print(f"A/B Test Results: {results['t_test']}")

# 4. Purchase prediction
user_features['will_purchase'] = (user_features['user_id'] % 10 < 3).astype(int)

predictor = PurchasePredictor()
X, y = predictor.prepare_features(user_features, 'will_purchase')
train_results = predictor.train(X, y)

print(f"Model Performance: {train_results['test_roc_auc']:.4f}")
```

## A/B Testing Example

```python
from shopping_app_ds.analysis.ab_testing import ABTestAnalyzer
import pandas as pd

# Sample data
df = pd.DataFrame({
    'user_id': range(1000),
    'variant': ['control'] * 500 + ['treatment'] * 500,
    'engagement_score': [0.5] * 500 + [0.6] * 500  # Treatment has higher engagement
})

analyzer = ABTestAnalyzer(alpha=0.05)
results = analyzer.analyze_test(df, 'variant', 'engagement_score', is_binary=False)

print(f"Control Mean: {results['t_test']['control_mean']:.2f}")
print(f"Treatment Mean: {results['t_test']['treatment_mean']:.2f}")
print(f"Lift: {results['t_test']['lift_percentage']:.2f}%")
print(f"P-value: {results['t_test']['p_value']:.4f}")
print(f"Significant: {results['t_test']['is_significant']}")
```

## ML Model Example

```python
from shopping_app_ds.models.purchase_predictor import PurchasePredictor
import pandas as pd
import numpy as np

# Create sample data
np.random.seed(42)
df = pd.DataFrame({
    'user_id': range(1000),
    'feature1': np.random.randn(1000),
    'feature2': np.random.randn(1000),
    'feature3': np.random.randn(1000),
    'will_purchase': (np.random.rand(1000) > 0.7).astype(int)
})

# Train model
predictor = PurchasePredictor(model_type='random_forest')
X, y = predictor.prepare_features(df, 'will_purchase')
results = predictor.train(X, y)

print(f"Accuracy: {results['test_accuracy']:.4f}")
print(f"ROC-AUC: {results['test_roc_auc']:.4f}")

# Get feature importance
importance = predictor.get_feature_importance()
print(importance)
```

## Recommendation Example

```python
from shopping_app_ds.models.recommendation_engine import RecommendationEngine
import pandas as pd

# Sample transaction data
transactions = pd.DataFrame({
    'user_id': [1, 1, 2, 2, 3, 3],
    'product_id': ['A', 'B', 'A', 'C', 'B', 'C']
})

# Fit and recommend
engine = RecommendationEngine(method='collaborative')
engine.fit_collaborative(transactions)

recommendations = engine.recommend(user_id=1, n_recommendations=5)
print(recommendations)
```

## SQL Query Example

```python
from shopping_app_ds.utils.database import DatabaseManager

db = DatabaseManager()

# Execute complex query
query = """
SELECT 
    u.country,
    COUNT(DISTINCT u.user_id) as total_users,
    COUNT(DISTINCT t.user_id) as users_with_purchases,
    CAST(COUNT(DISTINCT t.user_id) AS FLOAT) / COUNT(DISTINCT u.user_id) * 100 as conversion_rate
FROM users u
LEFT JOIN transactions t ON u.user_id = t.user_id
GROUP BY u.country
"""

results = db.execute_query(query)
print(results)
```

