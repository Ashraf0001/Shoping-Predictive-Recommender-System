# Shopping App Data Science Project

A comprehensive data science project demonstrating end-to-end analysis capabilities for a shopping companion app, built for portfolio and job application purposes.

## 🎯 Project Overview

This project showcases a complete data science workflow including:

- **Data Engineering**: Loading, cleaning, and organizing raw mobile app data
- **Statistical Analysis**: A/B testing with proper statistical rigor
- **Machine Learning**: Predictive models for purchase behavior and recommendations
- **SQL Analytics**: Complex queries for data aggregation and insights
- **Business Intelligence**: Translating technical findings into actionable insights

## ✨ Key Features

### Data Processing
- Hybrid dataset combining public e-commerce data with simulated mobile app features
- Comprehensive data cleaning and validation
- Feature engineering for ML-ready datasets

### A/B Testing
- Statistical hypothesis testing (t-tests, chi-square tests)
- Power analysis and effect size calculations
- Confidence intervals and visualization

### Machine Learning Models
- **Purchase Prediction**: Binary classification model to predict user purchases
- **Recommendation Engine**: Collaborative and content-based filtering for item recommendations

### Analytics
- User segmentation and behavior analysis
- Cohort analysis and retention metrics
- Revenue and engagement tracking

## 🚀 Quick Start

### Prerequisites

- Python 3.12+
- `uv` package manager (recommended)
- Docker and Docker Compose (for PostgreSQL database)

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd shopping-app-ds

# Install dependencies
uv sync

# Start PostgreSQL database with Docker
docker-compose up -d

# Generate and load data
uv run python scripts/generate_data.py

# Start Jupyter
uv run jupyter lab
```

See [DOCKER.md](DOCKER.md) for detailed Docker setup instructions.

### Basic Usage

```python
from shopping_app_ds.utils.database import DatabaseManager
from shopping_app_ds.analysis.ab_testing import ABTestAnalyzer
from shopping_app_ds.models.purchase_predictor import PurchasePredictor

# Load data
db = DatabaseManager()
users_df = db.execute_query("SELECT * FROM users")

# A/B testing
analyzer = ABTestAnalyzer()
results = analyzer.analyze_test(df, 'variant', 'metric')

# ML model
predictor = PurchasePredictor()
X, y = predictor.prepare_features(df, 'target')
results = predictor.train(X, y)
```

## 📁 Project Structure

```
shopping-app-ds/
├── data/              # Data files (raw, processed, external)
├── notebooks/         # Jupyter notebooks for analysis
├── src/              # Source code
│   ├── data_processing/
│   ├── analysis/
│   ├── models/
│   └── utils/
├── sql/              # SQL queries and schema
├── docs/             # Documentation (MkDocs)
├── scripts/          # Utility scripts
└── reports/          # Generated reports
```

## 📚 Documentation

Comprehensive documentation is available using MkDocs:

```bash
# Build documentation
uv run mkdocs build

# Serve documentation locally
uv run mkdocs serve
```

Visit `http://127.0.0.1:8000` to view the documentation.

## 🛠️ Technologies

- **Python**: pandas, numpy, scikit-learn, statsmodels
- **SQL**: PostgreSQL (via Docker, simulating cloud data warehouse)
- **Visualization**: matplotlib, seaborn, plotly
- **Documentation**: MkDocs with Material theme
- **Package Management**: uv

## 📊 Notebooks

- `01_data_exploration.ipynb`: Complete workflow demonstration
  - Data loading and exploration
  - Statistical analysis
  - A/B testing
  - Machine learning models

## 🔬 Key Capabilities Demonstrated

1. **Data Engineering**: Clean, transform, and organize raw mobile app data
2. **Statistical Rigor**: Proper A/B testing methodology with statistical significance
3. **Machine Learning**: Production-ready ML models with proper evaluation
4. **SQL Proficiency**: Complex queries for data aggregation and analysis
5. **Business Acumen**: Translate technical findings into actionable insights
6. **Code Quality**: Modular, well-documented, maintainable code

## 📝 License

This project is for demonstration and portfolio purposes.

## 👤 Author

Created as a portfolio project to demonstrate data science skills.

