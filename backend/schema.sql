create database tradeflow_main;
use tradeflow_main;
-- USERS TABLE: Stores user info and access tokens
CREATE TABLE users (
    user_id VARCHAR(50) PRIMARY KEY,
    access_token TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- HOLDING CONFIG TABLE: User's custom lot settings for each holding
CREATE TABLE holding_config (
    user_id VARCHAR(50) NOT NULL,
    symbol VARCHAR(20) NOT NULL,
    lots INT DEFAULT 1,
    PRIMARY KEY (user_id, symbol),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

-- WATCHLIST TABLE: Stores user's watchlisted stocks
CREATE TABLE watchlist (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id VARCHAR(50) NOT NULL,
    symbol VARCHAR(30) NOT NULL,
    exchange VARCHAR(10) NOT NULL,
    segment VARCHAR(20) DEFAULT 'NSE',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

-- Optionally store ORDER LOG (if needed for recordkeeping beyond Kite API):
CREATE TABLE orders (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id VARCHAR(50) NOT NULL,
    order_id VARCHAR(50),
    symbol VARCHAR(30),
    exchange VARCHAR(10),
    transaction_type VARCHAR(10),
    quantity INT,
    order_type VARCHAR(20),
    product VARCHAR(10),
    price DECIMAL(10,2),
    placed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);
CREATE TABLE vendor_users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(100) NOT NULL,
    contact_number VARCHAR(20) NOT NULL,
    user_id VARCHAR(50) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (user_id)
);
CREATE TABLE vendor_portfolio (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id VARCHAR(50) NOT NULL,
    symbol VARCHAR(20) NOT NULL,
    exchange VARCHAR(10) DEFAULT 'NSE',
    quantity INT DEFAULT 0,
    buy_price DECIMAL(10,2) DEFAULT 0,
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES vendor_users(user_id) ON DELETE CASCADE
);


# full version
CREATE DATABASE IF NOT EXISTS tradeflow_main;
USE tradeflow_main;

-- USERS TABLE
CREATE TABLE IF NOT EXISTS users (
    user_id VARCHAR(50) PRIMARY KEY,
    access_token TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- HOLDING CONFIG
CREATE TABLE IF NOT EXISTS holding_config (
    user_id VARCHAR(50) NOT NULL,
    symbol VARCHAR(20) NOT NULL,
    lots INT DEFAULT 1,
    PRIMARY KEY (user_id, symbol),
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

-- WATCHLIST
CREATE TABLE IF NOT EXISTS watchlist (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id VARCHAR(50) NOT NULL,
    symbol VARCHAR(30) NOT NULL,
    exchange VARCHAR(10) NOT NULL,
    segment VARCHAR(20) DEFAULT 'NSE',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

-- ORDERS LOG
CREATE TABLE IF NOT EXISTS orders (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id VARCHAR(50) NOT NULL,
    order_id VARCHAR(50),
    symbol VARCHAR(30),
    exchange VARCHAR(10),
    transaction_type VARCHAR(10),
    quantity INT,
    order_type VARCHAR(20),
    product VARCHAR(10),
    price DECIMAL(10,2),
    placed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

-- VENDOR USERS
CREATE TABLE IF NOT EXISTS vendor_users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(100) NOT NULL,
    contact_number VARCHAR(20) NOT NULL,
    user_id VARCHAR(50) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (user_id)
);

-- VENDOR PORTFOLIO
CREATE TABLE IF NOT EXISTS vendor_portfolio (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id VARCHAR(50) NOT NULL,
    symbol VARCHAR(20) NOT NULL,
    exchange VARCHAR(10) DEFAULT 'NSE',
    quantity INT DEFAULT 0,
    buy_price DECIMAL(10,2) DEFAULT 0,
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES vendor_users(user_id) ON DELETE CASCADE
);

-- ✅ OPTIONAL: LOG QUERIES WITH MARGIN SNAPSHOT (optional cache)
CREATE TABLE IF NOT EXISTS stock_queries (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id VARCHAR(50) NOT NULL,
    symbol VARCHAR(30) NOT NULL,
    exchange VARCHAR(10) NOT NULL,
    price DECIMAL(10,2),
    ohlc JSON,
    margin JSON,
    query_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);
