-- Shopping App Data Science Project Database Schema
-- PostgreSQL database schema for storing user data, events, A/B test assignments, and transactions

-- Users table: Core user information
CREATE TABLE IF NOT EXISTS users (
    user_id SERIAL PRIMARY KEY,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    country VARCHAR(10),
    language VARCHAR(10),
    device_type VARCHAR(20),
    app_version VARCHAR(10)
);

-- App sessions: Track user sessions
CREATE TABLE IF NOT EXISTS app_sessions (
    session_id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    session_start TIMESTAMP NOT NULL,
    session_end TIMESTAMP,
    session_duration_seconds INTEGER,
    items_viewed INTEGER DEFAULT 0,
    recipes_viewed INTEGER DEFAULT 0,
    deals_clicked INTEGER DEFAULT 0,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

-- User events: Track various user interactions
CREATE TABLE IF NOT EXISTS user_events (
    event_id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    session_id INTEGER,
    event_type VARCHAR(50) NOT NULL,  -- 'item_view', 'recipe_view', 'deal_click', 'purchase', etc.
    event_timestamp TIMESTAMP NOT NULL,
    item_id VARCHAR(50),
    category VARCHAR(50),
    value REAL,
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    FOREIGN KEY (session_id) REFERENCES app_sessions(session_id)
);

-- A/B test assignments: Track which users are in which test groups
CREATE TABLE IF NOT EXISTS ab_test_assignments (
    assignment_id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    test_name VARCHAR(100) NOT NULL,
    variant VARCHAR(20) NOT NULL,  -- 'control' or 'treatment'
    assigned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id),
    UNIQUE(user_id, test_name)
);

-- Transactions: Purchase data
CREATE TABLE IF NOT EXISTS transactions (
    transaction_id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    transaction_timestamp TIMESTAMP NOT NULL,
    total_amount REAL NOT NULL,
    item_count INTEGER NOT NULL,
    category VARCHAR(50),
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

-- Transaction items: Individual items in transactions
CREATE TABLE IF NOT EXISTS transaction_items (
    item_id SERIAL PRIMARY KEY,
    transaction_id INTEGER NOT NULL,
    product_id VARCHAR(50) NOT NULL,
    product_name VARCHAR(200),
    category VARCHAR(50),
    quantity INTEGER DEFAULT 1,
    price REAL NOT NULL,
    FOREIGN KEY (transaction_id) REFERENCES transactions(transaction_id)
);

-- User shopping lists: Items users have added to their shopping lists
CREATE TABLE IF NOT EXISTS shopping_lists (
    list_id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    item_count INTEGER DEFAULT 0,
    FOREIGN KEY (user_id) REFERENCES users(user_id)
);

-- Shopping list items: Individual items in shopping lists
CREATE TABLE IF NOT EXISTS shopping_list_items (
    list_item_id SERIAL PRIMARY KEY,
    list_id INTEGER NOT NULL,
    product_id VARCHAR(50) NOT NULL,
    product_name VARCHAR(200),
    category VARCHAR(50),
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    purchased BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (list_id) REFERENCES shopping_lists(list_id)
);

-- Indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_sessions_user_id ON app_sessions(user_id);
CREATE INDEX IF NOT EXISTS idx_events_user_id ON user_events(user_id);
CREATE INDEX IF NOT EXISTS idx_events_timestamp ON user_events(event_timestamp);
CREATE INDEX IF NOT EXISTS idx_ab_test_user_id ON ab_test_assignments(user_id);
CREATE INDEX IF NOT EXISTS idx_transactions_user_id ON transactions(user_id);
CREATE INDEX IF NOT EXISTS idx_transactions_timestamp ON transactions(transaction_timestamp);
CREATE INDEX IF NOT EXISTS idx_shopping_lists_user_id ON shopping_lists(user_id);

