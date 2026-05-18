-- Seed: sample_users.sql
-- Description: Insert sample user data for testing

-- Normal users
INSERT INTO users (
    user_id, email, phone_number, full_name, account_type, account_status,
    registered_country, registered_city, trust_score, verification_level,
    is_verified, is_trusted, created_at
) VALUES 
    ('USR_001', 'john.doe@example.com', '+1234567890', 'John Doe', 'premium', 'active',
     'USA', 'New York', 0.92, 3, TRUE, TRUE, NOW() - INTERVAL '365 days'),
    ('USR_002', 'jane.smith@example.com', '+1234567891', 'Jane Smith', 'standard', 'active',
     'USA', 'Los Angeles', 0.88, 2, TRUE, TRUE, NOW() - INTERVAL '180 days'),
    ('USR_003', 'bob.johnson@example.com', '+1234567892', 'Bob Johnson', 'standard', 'active',
     'USA', 'Chicago', 0.85, 2, TRUE, FALSE, NOW() - INTERVAL '90 days'),
    ('USR_004', 'alice.williams@example.com', '+1234567893', 'Alice Williams', 'business', 'active',
     'USA', 'Houston', 0.95, 3, TRUE, TRUE, NOW() - INTERVAL '720 days'),
    ('USR_005', 'charlie.brown@example.com', '+1234567894', 'Charlie Brown', 'standard', 'active',
     'USA', 'Phoenix', 0.82, 1, TRUE, FALSE, NOW() - INTERVAL '45 days'),
    ('USR_006', 'diana.prince@example.com', '+1234567895', 'Diana Prince', 'premium', 'active',
     'Canada', 'Toronto', 0.90, 3, TRUE, TRUE, NOW() - INTERVAL '300 days'),
    ('USR_007', 'edward.norton@example.com', '+1234567896', 'Edward Norton', 'standard', 'active',
     'UK', 'London', 0.87, 2, TRUE, FALSE, NOW() - INTERVAL '120 days'),
    ('USR_008', 'fiona.green@example.com', '+1234567897', 'Fiona Green', 'business', 'active',
     'Australia', 'Sydney', 0.91, 3, TRUE, TRUE, NOW() - INTERVAL '200 days'),
    ('USR_009', 'george.harris@example.com', '+1234567898', 'George Harris', 'standard', 'active',
     'Germany', 'Berlin', 0.84, 2, TRUE, FALSE, NOW() - INTERVAL '60 days'),
    ('USR_010', 'hannah.martin@example.com', '+1234567899', 'Hannah Martin', 'premium', 'active',
     'France', 'Paris', 0.89, 3, TRUE, TRUE, NOW() - INTERVAL '150 days');

-- Suspicious users (higher risk)
INSERT INTO users (
    user_id, email, phone_number, full_name, account_type, account_status,
    registered_country, registered_city, trust_score, verification_level,
    is_verified, is_trusted, user_risk_score, user_risk_level, is_blacklisted,
    created_at
) VALUES 
    ('USR_011', 'risky.user1@example.com', '+1234567800', 'Risky User One', 'standard', 'active',
     'Nigeria', 'Lagos', 0.25, 0, FALSE, FALSE, 0.85, 'high', FALSE,
     NOW() - INTERVAL '30 days'),
    ('USR_012', 'risky.user2@example.com', '+1234567801', 'Risky User Two', 'standard', 'suspended',
     'Russia', 'Moscow', 0.15, 0, FALSE, FALSE, 0.92, 'high', TRUE,
     NOW() - INTERVAL '15 days'),
    ('USR_013', 'risky.user3@example.com', '+1234567802', 'Risky User Three', 'standard', 'active',
     'Ukraine', 'Kyiv', 0.35, 1, FALSE, FALSE, 0.78, 'medium', FALSE,
     NOW() - INTERVAL '45 days'),
    ('USR_014', 'risky.user4@example.com', '+1234567803', 'Risky User Four', 'business', 'blocked',
     'North Korea', 'Pyongyang', 0.05, 0, FALSE, FALSE, 0.98, 'high', TRUE,
     NOW() - INTERVAL '10 days'),
    ('USR_015', 'risky.user5@example.com', '+1234567804', 'Risky User Five', 'standard', 'active',
     'Iran', 'Tehran', 0.20, 0, FALSE, FALSE, 0.88, 'high', FALSE,
     NOW() - INTERVAL '20 days');

-- Update user device information
UPDATE users SET 
    registered_devices = '["DEV_001", "DEV_002", "DEV_003"]'::JSONB
WHERE user_id = 'USR_001';

UPDATE users SET 
    registered_devices = '["DEV_004", "DEV_005"]'::JSONB
WHERE user_id = 'USR_002';

UPDATE users SET 
    common_locations = '["New York, USA", "Boston, USA"]'::JSONB
WHERE user_id = 'USR_001';

UPDATE users SET 
    common_locations = '["Los Angeles, USA", "San Francisco, USA"]'::JSONB
WHERE user_id = 'USR_002';

-- Update alert preferences
UPDATE users SET 
    alert_preferences = '{"email": true, "sms": false, "webhook": true}'::JSONB
WHERE verification_level >= 2;

-- Update risk scores based on transaction history
UPDATE users SET
    user_risk_score = (
        SELECT COALESCE(AVG(risk_score), 0) 
        FROM transactions 
        WHERE transactions.user_id = users.user_id
    ),
    user_risk_level = CASE
        WHEN user_risk_score > 0.7 THEN 'high'
        WHEN user_risk_score > 0.4 THEN 'medium'
        ELSE 'low'
    END;