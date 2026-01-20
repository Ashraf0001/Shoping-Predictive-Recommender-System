"""Recommendation engine for shopping list items."""

import pandas as pd
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.feature_extraction.text import TfidfVectorizer
from typing import List, Dict, Optional
import warnings
warnings.filterwarnings('ignore')


class RecommendationEngine:
    """Recommends items for users' shopping lists."""
    
    def __init__(self, method: str = 'collaborative'):
        """
        Initialize the recommendation engine.
        
        Args:
            method: Recommendation method ('collaborative', 'content_based', 'hybrid')
        """
        self.method = method
        self.user_item_matrix = None
        self.item_similarity_matrix = None
        self.user_similarity_matrix = None
        self.item_features = None
        self.vectorizer = None
        self.is_fitted = False
    
    def fit_collaborative(self, transactions_df: pd.DataFrame, 
                         user_col: str = 'user_id', item_col: str = 'product_id'):
        """
        Fit collaborative filtering model.
        
        Args:
            transactions_df: DataFrame with user-item interactions
            user_col: Column name for users
            item_col: Column name for items
        """
        # Create user-item matrix
        user_item_counts = transactions_df.groupby([user_col, item_col]).size().reset_index(name='count')
        self.user_item_matrix = user_item_counts.pivot(
            index=user_col, columns=item_col, values='count'
        ).fillna(0)
        
        # Calculate item-item similarity
        self.item_similarity_matrix = cosine_similarity(self.user_item_matrix.T)
        self.item_similarity_df = pd.DataFrame(
            self.item_similarity_matrix,
            index=self.user_item_matrix.columns,
            columns=self.user_item_matrix.columns
        )
        
        # Calculate user-user similarity
        self.user_similarity_matrix = cosine_similarity(self.user_item_matrix)
        self.user_similarity_df = pd.DataFrame(
            self.user_similarity_matrix,
            index=self.user_item_matrix.index,
            columns=self.user_item_matrix.index
        )
        
        self.is_fitted = True
    
    def fit_content_based(self, items_df: pd.DataFrame, item_col: str = 'product_id',
                         feature_cols: Optional[List[str]] = None):
        """
        Fit content-based filtering model.
        
        Args:
            items_df: DataFrame with item features
            item_col: Column name for items
            feature_cols: Columns to use as features (None for all except item_col)
        """
        if feature_cols is None:
            feature_cols = [col for col in items_df.columns if col != item_col]
        
        # Create text features from categorical columns
        text_features = items_df[feature_cols].astype(str).agg(' '.join, axis=1)
        
        # Use TF-IDF for text features
        self.vectorizer = TfidfVectorizer(max_features=100, stop_words='english')
        item_features = self.vectorizer.fit_transform(text_features)
        
        # Calculate item-item similarity
        self.item_similarity_matrix = cosine_similarity(item_features)
        self.item_similarity_df = pd.DataFrame(
            self.item_similarity_matrix,
            index=items_df[item_col],
            columns=items_df[item_col]
        )
        
        self.item_features = items_df.set_index(item_col)
        self.is_fitted = True
    
    def recommend_items_collaborative(self, user_id: int, n_recommendations: int = 10,
                                      items_to_exclude: Optional[List] = None) -> List[Dict]:
        """
        Recommend items using collaborative filtering.
        
        Args:
            user_id: User ID
            n_recommendations: Number of recommendations
            items_to_exclude: Items to exclude from recommendations
            
        Returns:
            List of recommended items with scores
        """
        if not self.is_fitted:
            raise ValueError("Model must be fitted before making recommendations")
        
        if user_id not in self.user_item_matrix.index:
            # Cold start: return popular items
            popular_items = self.user_item_matrix.sum().sort_values(ascending=False)
            recommendations = [
                {'item_id': item_id, 'score': score}
                for item_id, score in popular_items.head(n_recommendations).items()
            ]
            return recommendations
        
        # Get user's purchased items
        user_items = self.user_item_matrix.loc[user_id]
        user_purchased = user_items[user_items > 0].index.tolist()
        
        if items_to_exclude:
            user_purchased.extend(items_to_exclude)
        
        # Calculate scores for all items
        scores = {}
        for item in self.user_item_matrix.columns:
            if item not in user_purchased:
                # Calculate weighted average similarity
                similar_items = self.item_similarity_df.loc[item, user_purchased]
                scores[item] = similar_items.sum()
        
        # Get top recommendations
        top_items = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:n_recommendations]
        
        recommendations = [
            {'item_id': item_id, 'score': float(score)}
            for item_id, score in top_items
        ]
        
        return recommendations
    
    def recommend_items_content_based(self, item_id: str, n_recommendations: int = 10) -> List[Dict]:
        """
        Recommend items using content-based filtering.
        
        Args:
            item_id: Item ID to find similar items for
            n_recommendations: Number of recommendations
            
        Returns:
            List of recommended items with scores
        """
        if not self.is_fitted:
            raise ValueError("Model must be fitted before making recommendations")
        
        if item_id not in self.item_similarity_df.index:
            return []
        
        # Get similar items
        similar_items = self.item_similarity_df.loc[item_id].sort_values(ascending=False)
        similar_items = similar_items[similar_items.index != item_id]  # Exclude self
        
        recommendations = [
            {'item_id': item_id, 'score': float(score)}
            for item_id, score in similar_items.head(n_recommendations).items()
        ]
        
        return recommendations
    
    def recommend_items_hybrid(self, user_id: int, item_id: Optional[str] = None,
                              n_recommendations: int = 10,
                              collaborative_weight: float = 0.6) -> List[Dict]:
        """
        Hybrid recommendation combining collaborative and content-based filtering.
        
        Args:
            user_id: User ID
            item_id: Optional item ID for content-based recommendations
            n_recommendations: Number of recommendations
            collaborative_weight: Weight for collaborative filtering (0-1)
            
        Returns:
            List of recommended items with scores
        """
        if not self.is_fitted:
            raise ValueError("Model must be fitted before making recommendations")
        
        # Get collaborative recommendations
        collab_recs = self.recommend_items_collaborative(user_id, n_recommendations * 2)
        collab_scores = {rec['item_id']: rec['score'] for rec in collab_recs}
        
        # Get content-based recommendations if item_id provided
        if item_id:
            content_recs = self.recommend_items_content_based(item_id, n_recommendations * 2)
            content_scores = {rec['item_id']: rec['score'] for rec in content_recs}
            
            # Normalize scores
            if collab_scores:
                max_collab = max(collab_scores.values())
                collab_scores = {k: v / max_collab if max_collab > 0 else 0 
                               for k, v in collab_scores.items()}
            
            if content_scores:
                max_content = max(content_scores.values())
                content_scores = {k: v / max_content if max_content > 0 else 0 
                                for k, v in content_scores.items()}
            
            # Combine scores
            all_items = set(collab_scores.keys()) | set(content_scores.keys())
            hybrid_scores = {}
            for item in all_items:
                collab_score = collab_scores.get(item, 0)
                content_score = content_scores.get(item, 0)
                hybrid_scores[item] = (
                    collaborative_weight * collab_score +
                    (1 - collaborative_weight) * content_score
                )
        else:
            hybrid_scores = collab_scores
        
        # Get top recommendations
        top_items = sorted(hybrid_scores.items(), key=lambda x: x[1], reverse=True)[:n_recommendations]
        
        recommendations = [
            {'item_id': item_id, 'score': float(score)}
            for item_id, score in top_items
        ]
        
        return recommendations
    
    def recommend(self, user_id: int, item_id: Optional[str] = None,
                 n_recommendations: int = 10) -> List[Dict]:
        """
        Main recommendation method.
        
        Args:
            user_id: User ID
            item_id: Optional item ID for content-based recommendations
            n_recommendations: Number of recommendations
            
        Returns:
            List of recommended items with scores
        """
        if self.method == 'collaborative':
            return self.recommend_items_collaborative(user_id, n_recommendations)
        elif self.method == 'content_based':
            if item_id is None:
                raise ValueError("item_id required for content-based recommendations")
            return self.recommend_items_content_based(item_id, n_recommendations)
        elif self.method == 'hybrid':
            return self.recommend_items_hybrid(user_id, item_id, n_recommendations)
        else:
            raise ValueError(f"Unknown method: {self.method}")

