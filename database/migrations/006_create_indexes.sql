-- Migration: 006_create_indexes.sql
-- Description: Additional indexes for query performance optimization

-- Transactions table additional indexes
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_transactions_date_amount 
    ON transactions(DATE(timestamp), amount);
    
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_transactions_hour_risk 
    ON transactions(EXTRACT(HOUR FROM timestamp), risk_score);
    
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_transactions_week_fraud 
    ON transactions(DATE_TRUNC('week', timestamp), is_fraud);

-- Alerts table additional indexes
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_alerts_date_severity 
    ON alerts(DATE(created_at), severity);
    
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_alerts_resolution_time 
    ON alerts(created_at, resolved_at) WHERE resolved_at IS NOT NULL;
    
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_alerts_auto_resolved 
    ON alerts(auto_resolved, created_at) WHERE auto_resolved = TRUE;

-- Risk scores table additional indexes
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_risk_scores_components 
    ON risk_scores(ml_score, anomaly_score, velocity_score);
    
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_risk_scores_date_risk 
    ON risk_scores(DATE(created_at), total_risk_score);
    
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_risk_scores_action 
    ON risk_scores(recommended_action, created_at);

-- Users table additional indexes
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_users_trust_risk 
    ON users(trust_score, user_risk_score);
    
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_users_verification 
    ON users(verification_level, is_verified);

-- Combined indexes for common JOIN queries
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_transactions_user_alerts 
    ON transactions(user_id, id) INCLUDE (risk_score, is_fraud);
    
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_alerts_transaction_risk 
    ON alerts(transaction_id, risk_score) INCLUDE (status, severity);

-- GIN indexes for JSONB fields
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_transactions_explanation_gin 
    ON transactions USING GIN (explanation);
    
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_alerts_triggering_factors_gin 
    ON alerts USING GIN (triggering_factors);
    
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_risk_scores_feature_values_gin 
    ON risk_scores USING GIN (feature_values);

-- BRIN indexes for time-series data (space-efficient)
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_transactions_timestamp_brin 
    ON transactions USING BRIN (timestamp);
    
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_alerts_created_at_brin 
    ON alerts USING BRIN (created_at);
    
CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_risk_scores_created_at_brin 
    ON risk_scores USING BRIN (created_at);

-- Analyze tables to update statistics
ANALYZE transactions;
ANALYZE alerts;
ANALYZE risk_scores;
ANALYZE users;
ANALYZE model_metrics;

-- Add comments
COMMENT ON INDEX idx_transactions_date_amount IS 'Optimizes date range and amount queries';
COMMENT ON INDEX idx_alerts_date_severity IS 'Optimizes dashboard alert filtering';
COMMENT ON INDEX idx_transactions_explanation_gin IS 'Enables fast JSON search in explanations';
COMMENT ON INDEX idx_transactions_timestamp_brin IS 'Space-efficient index for time-series data';