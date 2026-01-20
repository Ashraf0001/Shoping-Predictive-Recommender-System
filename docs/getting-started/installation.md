# Installation

This guide will help you set up the Shopping App Data Science project on your local machine.

## Prerequisites

- Python 3.12 or higher
- `uv` package manager (recommended) or `pip`
- Docker and Docker Compose (for PostgreSQL database)

## Installation Steps

### 1. Clone the Repository

```bash
git clone <repository-url>
cd shopping-app-ds
```

### 2. Install Dependencies with uv

If you're using `uv` (recommended):

```bash
# Install uv if you haven't already
curl -LsSf https://astral.sh/uv/install.sh | sh

# Install project dependencies
uv sync
```

### 3. Install Dependencies with pip

Alternatively, using pip:

```bash
pip install -r requirements.txt
```

### 4. Verify Installation

```bash
python -c "import pandas, numpy, sklearn; print('Installation successful!')"
```

## Project Setup

### Start PostgreSQL Database

```bash
# Start the PostgreSQL database with Docker
docker-compose up -d

# Verify it's running
docker-compose ps
```

### Initialize Database

```bash
# Run the data generation script
uv run python scripts/generate_data.py
```

The database schema will be created automatically when the Docker container starts.

This will:
- Download the Online Retail dataset
- Generate simulated mobile app data
- Initialize the SQLite database
- Load all data into the database

### Run Jupyter Notebooks

```bash
# Start Jupyter Lab
uv run jupyter lab

# Or start Jupyter Notebook
uv run jupyter notebook
```

Navigate to the `notebooks/` directory to run the analysis notebooks.

## Development Setup

For development, install the package in editable mode:

```bash
uv pip install -e .
```

## Troubleshooting

### Common Issues

1. **Database not found**: Run `scripts/generate_data.py` first
2. **Import errors**: Make sure you're in the project root directory
3. **Missing dependencies**: Run `uv sync` or `pip install -r requirements.txt`

## Next Steps

- Read the [Quick Start Guide](quickstart.md)
- Explore the [Usage Examples](../examples/usage-examples.md)
- Check out the [API Reference](../api-reference/data-processing.md)

