-- Migration: 005_create_model_metrics.sql
-- Description: Create model_metrics table for tracking ML model performance

CREATE TABLE IF NOT EXISTS model_metrics (
    id SERIAL PRIMARY KEY,
    
    -- Model identification
    model_name VARCHAR(100) NOT NULL,
    model_version VARCHAR(50) NOT NULL,
    
    -- Performance metrics
    accuracy FLOAT,
    precision FLOAT,
    recall FLOAT,
    f1_score FLOAT,
    roc_auc FLOAT,
    average_precision FLOAT,
    
    -- Confusion matrix
    true_positives INTEGER,
    true_negatives INTEGER,
    false_positives INTEGER,
    false_negatives INTEGER,
    
    -- Training metrics
    training_time_seconds FLOAT,
    training_samples INTEGER,
    validation_samples INTEGER,
    
    -- Feature information
    features_used JSONB,
    feature_importance JSONB,
    
    -- Threshold information
    optimal_threshold FLOAT,
    current_threshold FLOAT,
    
    -- Model file information
    model_file_path VARCHAR(500),
    model_file_size_bytes BIGINT,
    
    -- Evaluation period
    evaluation_start_date TIMESTAMP,
    evaluation_end_date TIMESTAMP,
    
    -- Metadata
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    trained_by VARCHAR(100),
    is_current BOOLEAN DEFAULT FALSE,
    notes TEXT
);

-- Create indexes
CREATE INDEX idx_model_metrics_model_name ON model_metrics(model_name);
CREATE INDEX idx_model_metrics_version ON model_metrics(model_version);
CREATE INDEX idx_model_metrics_created_at ON model_metrics(created_at);
CREATE INDEX idx_model_metrics_is_current ON model_metrics(is_current);

-- Create composite indexes
CREATE INDEX idx_model_metrics_name_version ON model_metrics(model_name, model_version);
CREATE INDEX idx_model_metrics_current_metric ON model_metrics(is_current, f1_score);

-- Add comments
COMMENT ON TABLE model_metrics IS 'Tracks ML model performance metrics over time';
COMMENT ON COLUMN model_metrics.is_current IS 'Whether this is the current active model';
COMMENT ON COLUMN model_metrics.optimal_threshold IS 'Calculated optimal fraud threshold for this model';