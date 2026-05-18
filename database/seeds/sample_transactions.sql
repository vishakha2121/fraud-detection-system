-- Seed: sample_transactions.sql
-- Description: Insert sample transaction data for testing

-- Normal transactions (legitimate)
INSERT INTO transactions (
    transaction_id, amount, transaction_type, location, device_id, 
    ip_address, user_id, payment_method, merchant_category, 
    timestamp, risk_score, fraud_probability, is_fraud, risk_level
) VALUES 
    ('TXN_20241201120000_ABC123', 45.99, 'online', 'New York, USA', 'DEV_001', '192.168.1.100', 'USR_001', 'credit_card', 'retail', NOW() - INTERVAL '2 hours', 0.05, 0.08, FALSE, 'low'),
    ('TXN_20241201130000_DEF456', 127.50, 'in_store', 'Los Angeles, USA', 'DEV_002', '192.168.1.101', 'USR_002', 'debit_card', 'groceries', NOW() - INTERVAL '4 hours', 0.08, 0.10, FALSE, 'low'),
    ('TXN_20241201140000_GHI789', 89.99, 'online', 'Chicago, USA', 'DEV_003', '192.168.1.102', 'USR_003', 'paypal', 'electronics', NOW() - INTERVAL '6 hours', 0.12, 0.15, FALSE, 'low'),
    ('TXN_20241201150000_JKL012', 250.00, 'online', 'Houston, USA', 'DEV_001', '192.168.1.100', 'USR_001', 'credit_card', 'travel', NOW() - INTERVAL '1 day', 0.18, 0.20, FALSE, 'low'),
    ('TXN_20241201160000_MNO345', 75.25, 'atm', 'Phoenix, USA', 'DEV_004', '10.0.0.1', 'USR_004', 'debit_card', 'banking', NOW() - INTERVAL '2 days', 0.15, 0.18, FALSE, 'low'),
    ('TXN_20241201170000_PQR678', 450.00, 'online', 'Philadelphia, USA', 'DEV_005', '192.168.1.105', 'USR_005', 'credit_card', 'retail', NOW() - INTERVAL '3 days', 0.22, 0.25, FALSE, 'low'),
    ('TXN_20241201180000_STU901', 32.50, 'in_store', 'San Antonio, USA', 'DEV_006', '192.168.1.106', 'USR_006', 'debit_card', 'food', NOW() - INTERVAL '4 days', 0.05, 0.06, FALSE, 'low'),
    ('TXN_20241201190000_VWX234', 189.99, 'online', 'San Diego, USA', 'DEV_007', '192.168.1.107', 'USR_007', 'paypal', 'electronics', NOW() - INTERVAL '5 days', 0.14, 0.16, FALSE, 'low');

-- Medium risk transactions
INSERT INTO transactions (
    transaction_id, amount, transaction_type, location, device_id, 
    ip_address, user_id, payment_method, merchant_category, 
    timestamp, risk_score, fraud_probability, is_fraud, risk_level
) VALUES 
    ('TXN_20241201200000_YZA345', 1250.00, 'wire_transfer', 'London, UK', 'DEV_008', '192.168.1.108', 'USR_008', 'bank_transfer', 'finance', NOW() - INTERVAL '1 hour', 0.55, 0.58, FALSE, 'medium'),
    ('TXN_20241201210000_BCD678', 2800.00, 'online', 'Toronto, Canada', 'DEV_009', '192.168.1.109', 'USR_009', 'credit_card', 'luxury', NOW() - INTERVAL '3 hours', 0.62, 0.65, FALSE, 'medium'),
    ('TXN_20241201220000_EFG901', 3500.00, 'atm', 'Mexico City, Mexico', 'DEV_010', '10.0.0.2', 'USR_010', 'debit_card', 'banking', NOW() - INTERVAL '12 hours', 0.58, 0.60, FALSE, 'medium'),
    ('TXN_20241201230000_HIJ234', 4200.00, 'online', 'Sydney, Australia', 'DEV_NEW_001', '203.0.113.1', 'USR_001', 'crypto', 'crypto', NOW() - INTERVAL '1 day', 0.65, 0.68, FALSE, 'medium');

-- High risk / fraudulent transactions
INSERT INTO transactions (
    transaction_id, amount, transaction_type, location, device_id, 
    ip_address, user_id, payment_method, merchant_category, 
    timestamp, risk_score, fraud_probability, is_fraud, risk_level,
    explanation, risk_factors
) VALUES 
    ('TXN_20241201240000_KLM567', 8500.00, 'wire_transfer', 'Nigeria', 'DEV_UNKNOWN_001', '185.165.29.1', 'USR_011', 'bank_transfer', 'finance', 
     NOW() - INTERVAL '30 minutes', 0.89, 0.92, TRUE, 'high',
     '{"summary": "High amount transfer from high-risk location with new device"}',
     '["high_amount", "high_risk_location", "new_device", "unusual_hour"]'),
    
    ('TXN_20241201250000_NOP890', 12500.00, 'online', 'Russia', 'DEV_UNKNOWN_002', '94.180.79.1', 'USR_012', 'crypto', 'crypto',
     NOW() - INTERVAL '2 hours', 0.94, 0.96, TRUE, 'high',
     '{"summary": "Suspicious crypto transaction from Russia with unusual pattern"}',
     '["crypto_payment", "high_risk_location", "velocity", "amount_pattern"]'),
    
    ('TXN_20241201260000_QRS123', 2500.00, 'online', 'North Korea', 'DEV_UNKNOWN_003', '175.45.176.1', 'USR_013', 'credit_card', 'gambling',
     NOW() - INTERVAL '5 hours', 0.87, 0.90, TRUE, 'high',
     '{"summary": "Gambling transaction from restricted location"}',
     '["gambling_merchant", "restricted_location", "new_device"]'),
    
    ('TXN_20241201270000_TUV456', 15000.00, 'wire_transfer', 'Syria', 'DEV_UNKNOWN_004', '80.83.120.1', 'USR_014', 'bank_transfer', 'finance',
     NOW() - INTERVAL '1 day', 0.96, 0.98, TRUE, 'high',
     '{"summary": "Very large wire transfer from high-risk country"}',
     '["extreme_amount", "high_risk_location", "unusual_transaction_type"]'),
    
    ('TXN_20241201280000_WXY789', 3200.00, 'online', 'Iran', 'DEV_UNKNOWN_005', '94.182.182.1', 'USR_015', 'crypto', 'darknet',
     NOW() - INTERVAL '2 days', 0.91, 0.94, TRUE, 'high',
     '{"summary": "Darknet market transaction from sanctioned country"}',
     '["darknet_merchant", "sanctioned_country", "crypto_payment"]');

-- Update user statistics
UPDATE users SET 
    total_transaction_count = (
        SELECT COUNT(*) FROM transactions WHERE users.user_id = transactions.user_id
    ),
    avg_transaction_amount = (
        SELECT AVG(amount) FROM transactions WHERE users.user_id = transactions.user_id
    ),
    fraud_count = (
        SELECT COUNT(*) FROM transactions WHERE users.user_id = transactions.user_id AND is_fraud = TRUE
    ),
    last_transaction_at = (
        SELECT MAX(timestamp) FROM transactions WHERE users.user_id = transactions.user_id
    )
WHERE user_id IN (SELECT DISTINCT user_id FROM transactions);

-- Update fraud rates
UPDATE users SET 
    fraud_rate = fraud_count::FLOAT / NULLIF(total_transaction_count, 0)
WHERE total_transaction_count > 0;