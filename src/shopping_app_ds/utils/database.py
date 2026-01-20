"""Database utility module for PostgreSQL operations."""

import os
from pathlib import Path
from typing import Optional
import pandas as pd
import psycopg2
from psycopg2.extras import RealDictCursor
from sqlalchemy import create_engine, text
from sqlalchemy.pool import NullPool


class DatabaseManager:
    """Manages database connections and operations for the shopping app data."""
    
    def __init__(
        self,
        host: str = "localhost",
        port: int = 5432,
        database: str = "shopping_app_db",
        user: str = "shopping_user",
        password: str = "shopping_password"
    ):
        """
        Initialize the database manager.
        
        Args:
            host: Database host
            port: Database port
            database: Database name
            user: Database user
            password: Database password
        """
        self.host = host
        self.port = port
        self.database = database
        self.user = user
        self.password = password
        self.conn: Optional[psycopg2.extensions.connection] = None
        self.engine = None
    
    def get_connection_string(self) -> str:
        """Get PostgreSQL connection string."""
        return f"postgresql://{self.user}:{self.password}@{self.host}:{self.port}/{self.database}"
    
    def connect(self) -> psycopg2.extensions.connection:
        """Establish connection to the database."""
        if self.conn is None:
            try:
                self.conn = psycopg2.connect(
                    host=self.host,
                    port=self.port,
                    database=self.database,
                    user=self.user,
                    password=self.password,
                    connect_timeout=5
                )
            except psycopg2.OperationalError as e:
                raise ConnectionError(
                    f"Failed to connect to PostgreSQL database at {self.host}:{self.port}. "
                    f"Make sure Docker is running and the database is started with 'docker-compose up -d'. "
                    f"Original error: {e}"
                )
        return self.conn
    
    def get_engine(self):
        """Get SQLAlchemy engine for pandas operations."""
        if self.engine is None:
            self.engine = create_engine(
                self.get_connection_string(),
                poolclass=NullPool
            )
        return self.engine
    
    def close(self):
        """Close the database connection."""
        if self.conn:
            self.conn.close()
            self.conn = None
        if self.engine:
            self.engine.dispose()
            self.engine = None
    
    def execute_sql_file(self, sql_file_path: str):
        """
        Execute SQL commands from a file.
        
        Args:
            sql_file_path: Path to the SQL file
        """
        conn = self.connect()
        sql_path = Path(sql_file_path)
        
        with open(sql_path, 'r') as f:
            sql_script = f.read()
        
        # Split by semicolon and execute each statement
        cur = conn.cursor()
        try:
            for statement in sql_script.split(';'):
                statement = statement.strip()
                if statement:
                    cur.execute(statement)
            conn.commit()
        finally:
            cur.close()
    
    def initialize_schema(self):
        """Initialize the database schema from schema_postgres.sql."""
        schema_path = Path(__file__).parent.parent.parent.parent / "sql" / "schema_postgres.sql"
        self.execute_sql_file(str(schema_path))
    
    def execute_query(self, query: str, params: tuple = None) -> pd.DataFrame:
        """
        Execute a SELECT query and return results as a DataFrame.
        
        Args:
            query: SQL query string
            params: Optional parameters for parameterized queries
            
        Returns:
            DataFrame with query results
        """
        engine = self.get_engine()
        if params:
            df = pd.read_sql_query(query, engine, params=params)
        else:
            df = pd.read_sql_query(query, engine)
        return df
    
    def execute_update(self, query: str, params: tuple = None):
        """
        Execute an INSERT, UPDATE, or DELETE query.
        
        Args:
            query: SQL query string
            params: Optional parameters for parameterized queries
        """
        conn = self.connect()
        with conn.cursor() as cur:
            if params:
                cur.execute(query, params)
            else:
                cur.execute(query)
        conn.commit()
    
    def insert_dataframe(self, table_name: str, df: pd.DataFrame, if_exists: str = "append"):
        """
        Insert a DataFrame into a database table.
        
        Args:
            table_name: Name of the target table
            df: DataFrame to insert
            if_exists: What to do if table exists ('fail', 'replace', 'append')
        """
        engine = self.get_engine()
        df.to_sql(table_name, engine, if_exists=if_exists, index=False, method='multi')
    
    def __enter__(self):
        """Context manager entry."""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()

