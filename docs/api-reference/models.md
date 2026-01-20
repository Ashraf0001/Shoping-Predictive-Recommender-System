# Models API Reference

## PurchasePredictor

Predicts whether a user will make a purchase.

### Methods

- `prepare_features()`: Prepare features and target
- `train()`: Train the model
- `cross_validate()`: Perform cross-validation
- `predict()`: Make predictions
- `predict_proba()`: Get prediction probabilities
- `get_feature_importance()`: Get feature importance
- `plot_roc_curve()`: Plot ROC curve
- `plot_feature_importance()`: Plot feature importance
- `save_model()`: Save trained model
- `load_model()`: Load saved model

## RecommendationEngine

Recommends items for users' shopping lists.

### Methods

- `fit_collaborative()`: Fit collaborative filtering model
- `fit_content_based()`: Fit content-based filtering model
- `recommend()`: Main recommendation method
- `recommend_items_collaborative()`: Collaborative recommendations
- `recommend_items_content_based()`: Content-based recommendations
- `recommend_items_hybrid()`: Hybrid recommendations

