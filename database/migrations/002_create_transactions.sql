-- Migration: 002_create_transactions.sql
-- Description: Create transactions table for storing all transactions

CREATE TABLE IF NOT EXISTS transactions (
    id SERIAL PRIMARY KEY,
    transaction_id VARCHAR(100) UNIQUE NOT NULL,
    
    -- Transaction details
    amount FLOAT NOT NULL,
    transaction_type VARCHAR(50) NOT NULL,
    location VARCHAR(200),
    device_id VARCHAR(200),
    ip_address VARCHAR(50),
    user_id VARCHAR(100),
    
    -- Payment information
    payment_method VARCHAR(50) DEFAULT 'credit_card',
    merchant_category VARCHAR(100),
    merchant_name VARCHAR(200),
    
    -- Time information
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    time_of_day INTEGER,
    day_of_week INTEGER,
    is_weekend BOOLEAN DEFAULT FALSE,
    is_holiday BOOLEAN DEFAULT FALSE,
    
    -- Risk assessment
    risk_score FLOAT DEFAULT 0.0,
    fraud_probability FLOAT DEFAULT 0.0,
    is_fraud BOOLEAN DEFAULT FALSE,
    predicted_fraud BOOLEAN DEFAULT FALSE,
    risk_level VARCHAR(20) DEFAULT 'low',
    
    -- Model information
    model_used VARCHAR(50),
    individual_predictions JSONB,
    
    -- Explanation
    explanation JSONB,
    risk_factors JSONB,
    
    -- Velocity metrics
    velocity_1h INTEGER DEFAULT 0,
    velocity_24h INTEGER DEFAULT 0,
    avg_transaction_amount_7d FLOAT,
    transaction_count_24h INTEGER DEFAULT 0,
    
    -- Location and device
    is_international BOOLEAN DEFAULT FALSE,
    is_new_device BOOLEAN DEFAULT FALSE,
    is_new_location BOOLEAN DEFAULT FALSE,
    is_vpn_used BOOLEAN DEFAULT FALSE,
    
    -- Metadata
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    manually_flagged BOOLEAN DEFAULT FALSE,
    notes VARCHAR(500)
);

-- Create indexes
CREATE INDEX idx_transactions_transaction_id ON transactions(transaction_id);
CREATE INDEX idx_transactions_user_id ON transactions(user_id);
CREATE INDEX idx_transactions_timestamp ON transactions(timestamp);
CREATE INDEX idx_transactions_risk_score ON transactions(risk_score);
CREATE INDEX idx_transactions_is_fraud ON transactions(is_fraud);
CREATE INDEX idx_transactions_transaction_type ON transactions(transaction_type);
CREATE INDEX idx_transactions_merchant_category ON transactions(merchant_category);

-- Create composite indexes for common queries
CREATE INDEX idx_transactions_user_time ON transactions(user_id, timestamp);
CREATE INDEX idx_transactions_risk_time ON transactions(risk_score, timestamp);
CREATE INDEX idx_transactions_fraud_time ON transactions(is_fraud, timestamp);
CREATE INDEX idx_transactions_type_time ON transactions(transaction_type, timestamp);
CREATE INDEX idx_transactions_amount_risk ON transactions(amount, risk_score);

-- Create partial indexes for filtering
CREATE INDEX idx_transactions_high_risk ON transactions(risk_score) WHERE risk_score > 0.7;
CREATE INDEX idx_transactions_fraudulent ON transactions(is_fraud) WHERE is_fraud = TRUE;
CREATE INDEX idx_transactions_pending_review ON transactions(risk_score) WHERE risk_score BETWEEN 0.4 AND 0.7;

-- Add comments
COMMENT ON TABLE transactions IS 'Stores all transaction data with fraud detection results';
COMMENT ON COLUMN transactions.risk_score IS 'Calculated risk score (0-1)';
COMMENT ON COLUMN transactions.fraud_probability IS 'Probability of being fraudulent';
COMMENT ON COLUMN transactions.model_used IS 'ML model used for prediction';
COMMENT ON COLUMN transactions.explanation IS 'SHAP explanation for the prediction';