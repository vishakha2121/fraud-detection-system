#!/usr/bin/env python3
"""
Preprocess Data for Fraud Detection System
Feature engineering and data preprocessing for ML models
"""

import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler, LabelEncoder, RobustScaler
from sklearn.model_selection import train_test_split
import joblib
import argparse
import os
import sys
from datetime import datetime

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def load_data(file_path: str) -> pd.DataFrame:
    """
    Load transaction data from CSV file
    """
    print(f"Loading data from {file_path}...")
    df = pd.read_csv(file_path, parse_dates=['timestamp'])
    print(f"✅ Loaded {len(df)} transactions")
    return df

def extract_time_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Extract time-based features from timestamp
    """
    print("Extracting time features...")
    
    # Ensure timestamp is datetime
    if 'timestamp' in df.columns:
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        df['hour'] = df['timestamp'].dt.hour
        df['minute'] = df['timestamp'].dt.minute
        df['day_of_week'] = df['timestamp'].dt.dayofweek
        df['day_of_month'] = df['timestamp'].dt.day
        df['month'] = df['timestamp'].dt.month
        df['quarter'] = df['timestamp'].dt.quarter
        df['year'] = df['timestamp'].dt.year
        df['is_weekend'] = (df['day_of_week'] >= 5).astype(int)
        df['is_night'] = ((df['hour'] < 6) | (df['hour'] > 22)).astype(int)
        df['is_business_hours'] = ((df['hour'] >= 9) & (df['hour'] <= 17)).astype(int)
        df['is_early_morning'] = ((df['hour'] >= 0) & (df['hour'] < 6)).astype(int)
        df['is_late_night'] = ((df['hour'] >= 22) & (df['hour'] <= 23)).astype(int)
    
    return df

def extract_amount_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Extract amount-based features
    """
    print("Extracting amount features...")
    
    df['amount_log'] = np.log1p(df['amount'])
    df['amount_sqrt'] = np.sqrt(df['amount'])
    df['amount_squared'] = df['amount'] ** 2
    
    # Amount bins
    df['amount_bin'] = pd.cut(df['amount'], bins=[0, 100, 500, 1000, 5000, 10000, 50000, float('inf')], 
                              labels=['tiny', 'small', 'medium', 'large', 'very_large', 'huge', 'extreme'])
    
    # Flag for high amount
    df['is_high_amount'] = (df['amount'] > 1000).astype(int)
    df['is_very_high_amount'] = (df['amount'] > 5000).astype(int)
    
    return df

def extract_location_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Extract location-based features
    """
    print("Extracting location features...")
    
    # High risk countries
    high_risk_countries = ['Nigeria', 'Russia', 'North Korea', 'Syria', 'Iran', 'Ukraine']
    df['is_high_risk_location'] = df['location'].isin(high_risk_countries).astype(int)
    
    # Location risk score mapping
    location_risk = {
        'USA': 0.1, 'UK': 0.2, 'Canada': 0.1, 'Germany': 0.2,
        'France': 0.2, 'Australia': 0.1, 'Nigeria': 0.9, 'Russia': 0.8,
        'Ukraine': 0.7, 'North Korea': 1.0, 'Iran': 1.0, 'Other': 0.5
    }
    df['location_risk_score'] = df['location'].map(location_risk).fillna(0.5)
    
    return df

def extract_device_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Extract device and IP-based features
    """
    print("Extracting device features...")
    
    # Device frequency (if multiple transactions per device)
    if 'device_id' in df.columns:
        df['device_frequency'] = df.groupby('device_id')['device_id'].transform('count')
        df['is_new_device'] = (df['device_frequency'] == 1).astype(int)
    
    # Suspicious IPs
    suspicious_ips = ['185.165.29.1', '94.180.79.1', '175.45.176.1', '80.83.120.1']
    if 'ip_address' in df.columns:
        df['is_suspicious_ip'] = df['ip_address'].isin(suspicious_ips).astype(int)
        df['is_private_ip'] = df['ip_address'].str.startswith(('10.', '192.168.', '172.')).astype(int)
    
    return df

def extract_velocity_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Extract velocity features (transaction frequency)
    """
    print("Extracting velocity features...")
    
    # Sort by user and timestamp
    if 'user_id' in df.columns and 'timestamp' in df.columns:
        df = df.sort_values(['user_id', 'timestamp'])
        
        # Calculate time differences
        df['time_since_last_tx'] = df.groupby('user_id')['timestamp'].diff().dt.total_seconds().fillna(0)
        df['time_since_last_tx_hours'] = df['time_since_last_tx'] / 3600
        
        # Transaction count in last hour (simplified - would need window function in production)
        # For this script, we'll use the pre-calculated velocity fields if available
        if 'velocity_1h' not in df.columns:
            df['velocity_1h'] = 0
        if 'velocity_24h' not in df.columns:
            df['velocity_24h'] = 0
        
        # High velocity flag
        df['is_high_velocity'] = (df['velocity_1h'] > 3).astype(int)
        df['is_very_high_velocity'] = (df['velocity_24h'] > 10).astype(int)
    
    return df

def extract_user_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Extract user-based historical features
    """
    print("Extracting user features...")
    
    if 'user_id' in df.columns:
        # User transaction count
        df['user_tx_count'] = df.groupby('user_id')['user_id'].transform('count')
        
        # User average amount
        df['user_avg_amount'] = df.groupby('user_id')['amount'].transform('mean')
        
        # User max amount
        df['user_max_amount'] = df.groupby('user_id')['amount'].transform('max')
        
        # User fraud count (for training data only)
        if 'is_fraud' in df.columns:
            df['user_fraud_count'] = df.groupby('user_id')['is_fraud'].transform('sum')
            df['user_fraud_rate'] = df['user_fraud_count'] / df['user_tx_count']
        
        # Amount to user average ratio
        df['amount_to_avg_ratio'] = df['amount'] / df['user_avg_amount'].replace(0, 1)
        df['amount_to_avg_ratio'] = df['amount_to_avg_ratio'].clip(upper=10)
    
    return df

def encode_categorical_features(df: pd.DataFrame, fit_encoders: bool = True) -> pd.DataFrame:
    """
    Encode categorical features using Label Encoding
    """
    print("Encoding categorical features...")
    
    categorical_cols = ['transaction_type', 'payment_method', 'merchant_category', 'location']
    if 'amount_bin' in df.columns:
        categorical_cols.append('amount_bin')
    
    encoders = {}
    
    for col in categorical_cols:
        if col in df.columns:
            if fit_encoders:
                le = LabelEncoder()
                df[f'{col}_encoded'] = le.fit_transform(df[col].astype(str))
                encoders[col] = le
            else:
                # For prediction, we need to handle unseen categories
                le = LabelEncoder()
                le.classes_ = np.load(f'encoders/{col}_classes.npy', allow_pickle=True)
                df[f'{col}_encoded'] = df[col].astype(str).apply(
                    lambda x: le.transform([x])[0] if x in le.classes_ else -1
                )
    
    # Save encoders
    if fit_encoders:
        os.makedirs('encoders', exist_ok=True)
        for col, le in encoders.items():
            np.save(f'encoders/{col}_classes.npy', le.classes_)
    
    return df

def scale_features(df: pd.DataFrame, feature_cols: list, fit_scaler: bool = True) -> pd.DataFrame:
    """
    Scale numerical features using RobustScaler (less sensitive to outliers)
    """
    print("Scaling numerical features...")
    
    if fit_scaler:
        scaler = RobustScaler()
        df_scaled = scaler.fit_transform(df[feature_cols])
        # Save scaler
        joblib.dump(scaler, 'models/scaler.pkl')
    else:
        scaler = joblib.load('models/scaler.pkl')
        df_scaled = scaler.transform(df[feature_cols])
    
    # Create DataFrame with scaled features
    df_scaled_df = pd.DataFrame(df_scaled, columns=feature_cols)
    
    return df_scaled_df

def create_interaction_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Create interaction features between existing features
    """
    print("Creating interaction features...")
    
    # Amount interactions
    df['amount_hour_interaction'] = df['amount_log'] * df['hour']
    df['amount_weekend_interaction'] = df['amount_log'] * df['is_weekend']
    df['amount_night_interaction'] = df['amount_log'] * df['is_night']
    
    # Risk interactions
    if 'is_high_risk_location' in df.columns:
        df['risk_location_night'] = df['is_high_risk_location'] * df['is_night']
        df['risk_location_weekend'] = df['is_high_risk_location'] * df['is_weekend']
    
    # Velocity interactions
    if 'velocity_1h' in df.columns:
        df['velocity_amount_interaction'] = df['velocity_1h'] * df['amount_log']
    
    return df

def prepare_features(df: pd.DataFrame, target_col: str = 'is_fraud') -> tuple:
    """
    Prepare feature matrix and target vector
    """
    print("Preparing features for modeling...")
    
    # Define feature columns
    feature_cols = [
        'amount', 'amount_log', 'amount_sqrt',
        'hour', 'minute', 'day_of_week', 'day_of_month', 'month',
        'is_weekend', 'is_night', 'is_business_hours',
        'is_high_risk_location', 'location_risk_score',
        'device_frequency', 'is_new_device', 'is_suspicious_ip', 'is_private_ip',
        'velocity_1h', 'velocity_24h', 'is_high_velocity', 'is_very_high_velocity',
        'user_tx_count', 'user_avg_amount', 'user_max_amount', 'amount_to_avg_ratio',
        'transaction_type_encoded', 'payment_method_encoded', 'merchant_category_encoded',
        'amount_hour_interaction', 'amount_weekend_interaction', 'amount_night_interaction',
        'velocity_amount_interaction'
    ]
    
    # Add user fraud features if available (for training)
    if 'user_fraud_rate' in df.columns:
        feature_cols.append('user_fraud_rate')
    
    # Add risk interactions if available
    if 'risk_location_night' in df.columns:
        feature_cols.append('risk_location_night')
        feature_cols.append('risk_location_weekend')
    
    # Filter to available columns
    available_cols = [col for col in feature_cols if col in df.columns]
    print(f"Using {len(available_cols)} features")
    
    X = df[available_cols].copy()
    y = df[target_col].copy() if target_col in df.columns else None
    
    return X, y, available_cols

def split_data(X: pd.DataFrame, y: pd.Series, test_size: float = 0.2, val_size: float = 0.1):
    """
    Split data into train, validation, and test sets
    """
    print("Splitting data...")
    
    # First split: train+val vs test
    X_temp, X_test, y_temp, y_test = train_test_split(
        X, y, test_size=test_size, random_state=42, stratify=y
    )
    
    # Second split: train vs validation
    val_ratio = val_size / (1 - test_size)
    X_train, X_val, y_train, y_val = train_test_split(
        X_temp, y_temp, test_size=val_ratio, random_state=42, stratify=y_temp
    )
    
    print(f"Training set: {len(X_train)} samples")
    print(f"Validation set: {len(X_val)} samples")
    print(f"Test set: {len(X_test)} samples")
    
    return X_train, X_val, X_test, y_train, y_val, y_test

def save_processed_data(X_train, X_val, X_test, y_train, y_val, y_test, feature_cols, output_dir: str = "../data/processed/"):
    """
    Save processed data to CSV files
    """
    os.makedirs(output_dir, exist_ok=True)
    
    # Save feature matrices
    X_train.to_csv(f"{output_dir}/X_train.csv", index=False)
    X_val.to_csv(f"{output_dir}/X_val.csv", index=False)
    X_test.to_csv(f"{output_dir}/X_test.csv", index=False)
    
    # Save target vectors
    y_train.to_csv(f"{output_dir}/y_train.csv", index=False)
    y_val.to_csv(f"{output_dir}/y_val.csv", index=False)
    y_test.to_csv(f"{output_dir}/y_test.csv", index=False)
    
    # Save feature names
    with open(f"{output_dir}/feature_names.txt", 'w') as f:
        for col in feature_cols:
            f.write(f"{col}\n")
    
    print(f"✅ Processed data saved to {output_dir}")

def main():
    parser = argparse.ArgumentParser(description="Preprocess data for fraud detection")
    parser.add_argument("--input", type=str, default="../data/raw/transactions.csv", help="Input CSV file")
    parser.add_argument("--output", type=str, default="../data/processed/", help="Output directory")
    parser.add_argument("--test-size", type=float, default=0.2, help="Test set size")
    parser.add_argument("--val-size", type=float, default=0.1, help="Validation set size")
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("FRAUD DETECTION - DATA PREPROCESSING PIPELINE")
    print("=" * 60)
    
    # Load data
    df = load_data(args.input)
    
    # Extract features
    df = extract_time_features(df)
    df = extract_amount_features(df)
    df = extract_location_features(df)
    df = extract_device_features(df)
    df = extract_velocity_features(df)
    df = extract_user_features(df)
    df = create_interaction_features(df)
    
    # Encode categorical features
    df = encode_categorical_features(df, fit_encoders=True)
    
    # Prepare feature matrix and target
    X, y, feature_cols = prepare_features(df)
    
    # Split data
    X_train, X_val, X_test, y_train, y_val, y_test = split_data(X, y, args.test_size, args.val_size)
    
    # Scale features
    X_train_scaled = scale_features(X_train, feature_cols, fit_scaler=True)
    X_val_scaled = scale_features(X_val, feature_cols, fit_scaler=False)
    X_test_scaled = scale_features(X_test, feature_cols, fit_scaler=False)
    
    # Save processed data
    save_processed_data(X_train_scaled, X_val_scaled, X_test_scaled, y_train, y_val, y_test, feature_cols, args.output)
    
    print("\n" + "=" * 60)
    print("✅ PREPROCESSING COMPLETED SUCCESSFULLY!")
    print("=" * 60)

if __name__ == "__main__":
    main()