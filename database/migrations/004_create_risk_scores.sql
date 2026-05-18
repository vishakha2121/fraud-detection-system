-- Migration: 004_create_risk_scores.sql
-- Description: Create risk_scores table for storing historical risk scores

CREATE TABLE IF NOT EXISTS risk_scores (
    id SERIAL PRIMARY KEY,
    
    -- Relationships
    transaction_id VARCHAR(100),
    user_id VARCHAR(100),
    
    -- Score components
    total_risk_score FLOAT NOT NULL,
    fraud_probability FLOAT NOT NULL,
    
    -- Individual component scores
    ml_score FLOAT,
    anomaly_score FLOAT,
    velocity_score FLOAT,
    location_score FLOAT,
    amount_score FLOAT,
    time_score FLOAT,
    behavior_score FLOAT,
    
    -- Weights used for calculation
    component_weights JSONB,
    
    -- Model information
    model_version VARCHAR(50),
    model_name VARCHAR(50),
    
    -- Feature values at time of scoring
    feature_values JSONB,
    feature_importance JSONB,
    
    -- Risk level and recommendations
    risk_level VARCHAR(20),
    recommended_action VARCHAR(50),
    
    -- Explanation
    explanation JSONB,
    risk_factors JSONB,
    
    -- Confidence scores
    confidence_score FLOAT DEFAULT 0.0,
    calibration_score FLOAT DEFAULT 0.0,
    
    -- Threshold information
    threshold_used FLOAT,
    threshold_exceeded BOOLEAN DEFAULT FALSE,
    
    -- Audit information
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    calculated_by VARCHAR(100),
    
    -- Validation
    is_validated BOOLEAN DEFAULT FALSE,
    validation_notes VARCHAR(500),
    validated_by VARCHAR(100),
    validated_at TIMESTAMP
);

-- Create indexes
CREATE INDEX idx_risk_scores_transaction_id ON risk_scores(transaction_id);
CREATE INDEX idx_risk_scores_user_id ON risk_scores(user_id);
CREATE INDEX idx_risk_scores_total_risk ON risk_scores(total_risk_score);
CREATE INDEX idx_risk_scores_risk_level ON risk_scores(risk_level);
CREATE INDEX idx_risk_scores_created_at ON risk_scores(created_at);
CREATE INDEX idx_risk_scores_model_name ON risk_scores(model_name);

-- Create composite indexes
CREATE INDEX idx_risk_scores_user_time ON risk_scores(user_id, created_at);
CREATE INDEX idx_risk_scores_risk_time ON risk_scores(total_risk_score, created_at);
CREATE INDEX idx_risk_scores_threshold ON risk_scores(threshold_exceeded, created_at);

-- Create partial indexes
CREATE INDEX idx_risk_scores_high_risk ON risk_scores(total_risk_score) WHERE total_risk_score > 0.7;
CREATE INDEX idx_risk_scores_validated ON risk_scores(is_validated) WHERE is_validated = TRUE;

-- Add comments
COMMENT ON TABLE risk_scores IS 'Stores historical risk scores and their components';
COMMENT ON COLUMN risk_scores.total_risk_score IS 'Overall calculated risk score (0-1)';
COMMENT ON COLUMN risk_scores.recommended_action IS 'Action based on risk: allow, monitor, review, block';
COMMENT ON COLUMN risk_scores.confidence_score IS 'Model confidence in the prediction';