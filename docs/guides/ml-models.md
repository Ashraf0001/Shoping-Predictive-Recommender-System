# Machine Learning Models Guide

This guide explains the machine learning models implemented in this project.

## Purchase Prediction Model

Predict whether a user will make a purchase.

### Usage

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

### Model Types

- `random_forest`: Random Forest Classifier (default)
- `gradient_boosting`: Gradient Boosting Classifier
- `logistic_regression`: Logistic Regression

### Evaluation Metrics

The model provides comprehensive evaluation:

- Accuracy
- Precision
- Recall
- F1 Score
- ROC-AUC
- Confusion Matrix

### Feature Importance

```python
importance_df = predictor.get_feature_importance()
print(importance_df.head(10))
```

### Cross-Validation

```python
cv_results = predictor.cross_validate(X, y, cv=5)
print(f"Mean CV Score: {cv_results['mean_cv_score']:.4f}")
```

### Making Predictions

```python
predictions = predictor.predict(X_new)
probabilities = predictor.predict_proba(X_new)
```

## Recommendation Engine

Recommend items for users' shopping lists.

### Collaborative Filtering

```python
from shopping_app_ds.models.recommendation_engine import RecommendationEngine

engine = RecommendationEngine(method='collaborative')
engine.fit_collaborative(transactions_df)

recommendations = engine.recommend(user_id=123, n_recommendations=10)
```

### Content-Based Filtering

```python
engine = RecommendationEngine(method='content_based')
engine.fit_content_based(items_df, item_col='product_id')

recommendations = engine.recommend_items_content_based(
    item_id='ITEM_123',
    n_recommendations=10
)
```

### Hybrid Approach

```python
engine = RecommendationEngine(method='hybrid')
# Fit both methods first
engine.fit_collaborative(transactions_df)
engine.fit_content_based(items_df)

recommendations = engine.recommend_items_hybrid(
    user_id=123,
    item_id='ITEM_123',
    n_recommendations=10
)
```

## Model Persistence

### Save Model

```python
predictor.save_model('models/purchase_predictor.pkl')
```

### Load Model

```python
predictor.load_model('models/purchase_predictor.pkl')
```

## Visualization

### ROC Curve

```python
predictor.plot_roc_curve(X, y, save_path='roc_curve.png')
```

### Feature Importance

```python
predictor.plot_feature_importance(top_n=20, save_path='feature_importance.png')
```

## Best Practices

1. **Feature Engineering**: Create meaningful features
2. **Cross-Validation**: Use CV to assess model performance
3. **Hyperparameter Tuning**: Optimize model parameters
4. **Evaluation Metrics**: Choose appropriate metrics for your use case
5. **Model Interpretation**: Understand feature importance

## Next Steps

- See [Usage Examples](../examples/usage-examples.md)
- Check [API Reference](../api-reference/models.md)

