-- Migration: 001_create_users.sql
-- Description: Create users table for fraud detection system

CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR(100) UNIQUE NOT NULL,
    email VARCHAR(200) UNIQUE,
    phone_number VARCHAR(20),
    full_name VARCHAR(200),
    
    -- Account information
    account_type VARCHAR(50) DEFAULT 'standard',
    account_status VARCHAR(20) DEFAULT 'active',
    account_created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    account_verified_at TIMESTAMP,
    
    -- Risk profile
    user_risk_score FLOAT DEFAULT 0.0,
    user_risk_level VARCHAR(20) DEFAULT 'low',
    risk_profile JSONB,
    
    -- Behavioral metrics
    avg_transaction_amount FLOAT DEFAULT 0.0,
    total_transaction_count INTEGER DEFAULT 0,
    fraud_count INTEGER DEFAULT 0,
    fraud_rate FLOAT DEFAULT 0.0,
    
    -- Velocity limits
    daily_transaction_limit INTEGER DEFAULT 100,
    daily_amount_limit FLOAT DEFAULT 50000.0,
    current_daily_count INTEGER DEFAULT 0,
    current_daily_amount FLOAT DEFAULT 0.0,
    
    -- Location information
    registered_country VARCHAR(100),
    registered_city VARCHAR(100),
    common_locations JSONB,
    
    -- Device information
    registered_devices JSONB,
    trusted_devices JSONB,
    
    -- Payment methods
    saved_payment_methods JSONB,
    default_payment_method VARCHAR(50),
    
    -- Trust scores
    trust_score FLOAT DEFAULT 0.5,
    reputation_score FLOAT DEFAULT 0.5,
    verification_level INTEGER DEFAULT 0,
    
    -- Security flags
    is_verified BOOLEAN DEFAULT FALSE,
    is_trusted BOOLEAN DEFAULT FALSE,
    is_blacklisted BOOLEAN DEFAULT FALSE,
    has_2fa_enabled BOOLEAN DEFAULT FALSE,
    
    -- Alert preferences
    alert_preferences JSONB,
    
    -- Audit information
    last_login_at TIMESTAMP,
    last_transaction_at TIMESTAMP,
    last_risk_assessment_at TIMESTAMP,
    
    -- Metadata
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    notes TEXT,
    tags JSONB
);

-- Create indexes
CREATE INDEX idx_users_user_id ON users(user_id);
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_account_status ON users(account_status);
CREATE INDEX idx_users_risk_level ON users(user_risk_level);
CREATE INDEX idx_users_trust_score ON users(trust_score);
CREATE INDEX idx_users_last_transaction ON users(last_transaction_at);
CREATE INDEX idx_users_created_at ON users(created_at);

-- Create composite indexes
CREATE INDEX idx_users_status_risk ON users(account_status, user_risk_level);
CREATE INDEX idx_users_created_risk ON users(created_at, user_risk_score);

-- Add comments
COMMENT ON TABLE users IS 'Stores user information and risk profiles';
COMMENT ON COLUMN users.user_risk_score IS 'Overall risk score for the user (0-1)';
COMMENT ON COLUMN users.trust_score IS 'User trust score based on historical behavior';
COMMENT ON COLUMN users.verification_level IS 'User verification level (0-3)';