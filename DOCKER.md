# Docker Setup Guide

This project uses Docker to run a PostgreSQL database for a more production-like environment.

## Prerequisites

- Docker installed on your system
- Docker Compose installed

## Quick Start

### 1. Start the Database

```bash
docker-compose up -d
```

This will:
- Start a PostgreSQL 15 container
- Create the database schema automatically
- Expose the database on port 5432

### 2. Verify Database is Running

```bash
docker-compose ps
```

You should see the `shopping_app_db` container running.

### 3. Connect to Database (Optional)

```bash
docker-compose exec postgres psql -U shopping_user -d shopping_app_db
```

### 4. Stop the Database

```bash
docker-compose down
```

To also remove volumes (deletes all data):

```bash
docker-compose down -v
```

## Database Connection Details

- **Host**: localhost
- **Port**: 5432
- **Database**: shopping_app_db
- **User**: shopping_user
- **Password**: shopping_password

## Environment Variables

You can customize the database settings by creating a `.env` file:

```env
POSTGRES_USER=your_user
POSTGRES_PASSWORD=your_password
POSTGRES_DB=your_database
POSTGRES_PORT=5432
```

Then update `docker-compose.yml` to use these variables.

## Using the Database in Code

The `DatabaseManager` class is configured to connect to the Docker PostgreSQL instance by default:

```python
from shopping_app_ds.utils.database import DatabaseManager

# Uses default Docker connection settings
db = DatabaseManager()
db.connect()
```

To use custom settings:

```python
db = DatabaseManager(
    host="localhost",
    port=5432,
    database="shopping_app_db",
    user="shopping_user",
    password="shopping_password"
)
```

## Troubleshooting

### Port Already in Use

If port 5432 is already in use, change it in `docker-compose.yml`:

```yaml
ports:
  - "5433:5432"  # Use 5433 instead
```

Then update your connection settings accordingly.

### Database Not Initializing

Check the logs:

```bash
docker-compose logs postgres
```

### Reset Database

To completely reset the database:

```bash
docker-compose down -v
docker-compose up -d
```

## Production Considerations

For production use, you should:

1. Use strong passwords (set via environment variables)
2. Use Docker secrets or a secrets manager
3. Configure proper backup strategies
4. Use a managed database service (AWS RDS, Google Cloud SQL, etc.)
5. Set up connection pooling
6. Configure SSL/TLS connections

