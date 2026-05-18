#!/usr/bin/env python3
"""
Generate Synthetic Data for Fraud Detection System
Creates realistic transaction data for training and testing
"""

import numpy as np
import pandas as pd
import random
from datetime import datetime, timedelta
import uuid
import argparse
import os
import sys

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def generate_synthetic_transactions(
    n_transactions: int = 10000,
    fraud_ratio: float = 0.05,
    output_path: str = "../data/raw/transactions.csv",
    random_seed: int = 42
):
    """
    Generate synthetic transaction data for fraud detection
    
    Args:
        n_transactions: Number of transactions to generate
        fraud_ratio: Ratio of fraudulent transactions (0-1)
        output_path: Path to save the generated data
        random_seed: Random seed for reproducibility
    """
    
    # Set random seed for reproducibility
    np.random.seed(random_seed)
    random.seed(random_seed)
    
    print(f"Generating {n_transactions} synthetic transactions...")
    print(f"Target fraud ratio: {fraud_ratio*100:.1f}%")
    
    # Calculate number of fraud and normal transactions
    n_fraud = int(n_transactions * fraud_ratio)
    n_normal = n_transactions - n_fraud
    
    # Define transaction types and their risk levels
    transaction_types = {
        'online': {'normal_prob': 0.50, 'fraud_prob': 0.60, 'risk': 0.3},
        'in_store': {'normal_prob': 0.35, 'fraud_prob': 0.10, 'risk': 0.1},
        'atm': {'normal_prob': 0.10, 'fraud_prob': 0.15, 'risk': 0.2},
        'wire_transfer': {'normal_prob': 0.05, 'fraud_prob': 0.15, 'risk': 0.5}
    }
    
    # Define payment methods
    payment_methods = {
        'credit_card': {'normal_prob': 0.50, 'fraud_prob': 0.40},
        'debit_card': {'normal_prob': 0.30, 'fraud_prob': 0.25},
        'paypal': {'normal_prob': 0.15, 'fraud_prob': 0.20},
        'crypto': {'normal_prob': 0.03, 'fraud_prob': 0.10},
        'bank_transfer': {'normal_prob': 0.02, 'fraud_prob': 0.05}
    }
    
    # Define merchant categories
    merchant_categories = {
        'retail': {'normal_prob': 0.30, 'fraud_prob': 0.15},
        'grocery': {'normal_prob': 0.20, 'fraud_prob': 0.05},
        'electronics': {'normal_prob': 0.10, 'fraud_prob': 0.10},
        'travel': {'normal_prob': 0.08, 'fraud_prob': 0.10},
        'restaurant': {'normal_prob': 0.15, 'fraud_prob': 0.05},
        'gambling': {'normal_prob': 0.02, 'fraud_prob': 0.20},
        'crypto': {'normal_prob': 0.01, 'fraud_prob': 0.15},
        'adult': {'normal_prob': 0.01, 'fraud_prob': 0.10},
        'other': {'normal_prob': 0.13, 'fraud_prob': 0.10}
    }
    
    # Define locations and risk levels
    locations = {
        'USA': {'normal_prob': 0.60, 'fraud_prob': 0.20, 'risk': 0.1},
        'UK': {'normal_prob': 0.10, 'fraud_prob': 0.10, 'risk': 0.2},
        'Canada': {'normal_prob': 0.08, 'fraud_prob': 0.05, 'risk': 0.1},
        'Germany': {'normal_prob': 0.05, 'fraud_prob': 0.05, 'risk': 0.2},
        'France': {'normal_prob': 0.05, 'fraud_prob': 0.05, 'risk': 0.2},
        'Australia': {'normal_prob': 0.04, 'fraud_prob': 0.03, 'risk': 0.1},
        'Nigeria': {'normal_prob': 0.01, 'fraud_prob': 0.15, 'risk': 0.9},
        'Russia': {'normal_prob': 0.02, 'fraud_prob': 0.12, 'risk': 0.8},
        'Ukraine': {'normal_prob': 0.02, 'fraud_prob': 0.10, 'risk': 0.7},
        'North Korea': {'normal_prob': 0.00, 'fraud_prob': 0.05, 'risk': 1.0},
        'Iran': {'normal_prob': 0.00, 'fraud_prob': 0.05, 'risk': 1.0},
        'Other': {'normal_prob': 0.03, 'fraud_prob': 0.05, 'risk': 0.5}
    }
    
    # Generate normal transactions
    normal_transactions = []
    for i in range(n_normal):
        # Basic transaction data
        amount = np.random.exponential(200) + 10
        amount = min(amount, 10000)  # Cap at $10,000
        
        # Select transaction type based on normal probabilities
        tx_type = np.random.choice(
            list(transaction_types.keys()),
            p=[transaction_types[t]['normal_prob'] for t in transaction_types.keys()]
        )
        
        # Select location based on normal probabilities
        location = np.random.choice(
            list(locations.keys()),
            p=[locations[l]['normal_prob'] for l in locations.keys()]
        )
        
        # Select payment method
        payment = np.random.choice(
            list(payment_methods.keys()),
            p=[payment_methods[p]['normal_prob'] for p in payment_methods.keys()]
        )
        
        # Select merchant category
        merchant = np.random.choice(
            list(merchant_categories.keys()),
            p=[merchant_categories[m]['normal_prob'] for m in merchant_categories.keys()]
        )
        
        # Generate timestamp (last 30 days, business hours preferred)
        days_ago = np.random.randint(0, 30)
        hour = np.random.normal(14, 3)  # Peak around 2 PM
        hour = max(6, min(23, int(hour)))
        timestamp = datetime.now() - timedelta(days=days_ago, hours=24-hour)
        
        # Device and IP
        device_id = f"DEV_{np.random.randint(1000, 9999)}"
        ip_address = f"192.168.{np.random.randint(1, 255)}.{np.random.randint(1, 255)}"
        user_id = f"USR_{np.random.randint(1, 500)}"
        
        # Velocity metrics (normal pattern)
        velocity_1h = np.random.poisson(0.5)
        velocity_24h = np.random.poisson(3)
        
        transaction = {
            'transaction_id': str(uuid.uuid4()),
            'amount': round(amount, 2),
            'transaction_type': tx_type,
            'location': location,
            'device_id': device_id,
            'ip_address': ip_address,
            'user_id': user_id,
            'timestamp': timestamp,
            'payment_method': payment,
            'merchant_category': merchant,
            'merchant_name': f"Merchant_{np.random.randint(100, 999)}",
            'is_fraud': 0,
            'velocity_1h': velocity_1h,
            'velocity_24h': velocity_24h,
            'is_new_device': 0,
            'is_international': 1 if location != 'USA' else 0
        }
        
        normal_transactions.append(transaction)
    
    # Generate fraudulent transactions
    fraud_transactions = []
    for i in range(n_fraud):
        # Fraudulent transactions have different patterns
        amount = np.random.exponential(1000) + 100
        amount = min(amount, 50000)  # Cap at $50,000 for fraud
        
        # Fraud more likely in high-risk transaction types
        tx_type = np.random.choice(
            list(transaction_types.keys()),
            p=[transaction_types[t]['fraud_prob'] for t in transaction_types.keys()]
        )
        
        # Fraud more likely in high-risk locations
        location = np.random.choice(
            list(locations.keys()),
            p=[locations[l]['fraud_prob'] for l in locations.keys()]
        )
        
        # Fraud more likely with certain payment methods
        payment = np.random.choice(
            list(payment_methods.keys()),
            p=[payment_methods[p]['fraud_prob'] for p in payment_methods.keys()]
        )
        
        # Fraud more likely with risky merchant categories
        merchant = np.random.choice(
            list(merchant_categories.keys()),
            p=[merchant_categories[m]['fraud_prob'] for m in merchant_categories.keys()]
        )
        
        # Fraud often occurs at unusual hours
        hour = np.random.choice([0, 1, 2, 3, 4, 22, 23], p=[0.15, 0.15, 0.15, 0.15, 0.10, 0.15, 0.15])
        days_ago = np.random.randint(0, 15)  # More recent frauds
        timestamp = datetime.now() - timedelta(days=days_ago, hours=24-hour)
        
        # Fraud often uses new or suspicious devices
        device_id = f"DEV_{np.random.randint(10000, 99999)}"  # New device pattern
        ip_address = np.random.choice(['185.165.29.1', '94.180.79.1', '175.45.176.1', '80.83.120.1'])
        user_id = f"USR_{np.random.randint(1, 500)}"
        
        # Higher velocity for fraud
        velocity_1h = np.random.poisson(3)
        velocity_24h = np.random.poisson(15)
        
        transaction = {
            'transaction_id': str(uuid.uuid4()),
            'amount': round(amount, 2),
            'transaction_type': tx_type,
            'location': location,
            'device_id': device_id,
            'ip_address': ip_address,
            'user_id': user_id,
            'timestamp': timestamp,
            'payment_method': payment,
            'merchant_category': merchant,
            'merchant_name': f"Merchant_{np.random.randint(100, 999)}",
            'is_fraud': 1,
            'velocity_1h': velocity_1h,
            'velocity_24h': velocity_24h,
            'is_new_device': 1,
            'is_international': 1 if location != 'USA' else 0
        }
        
        fraud_transactions.append(transaction)
    
    # Combine all transactions
    all_transactions = normal_transactions + fraud_transactions
    
    # Shuffle the dataset
    random.shuffle(all_transactions)
    
    # Create DataFrame
    df = pd.DataFrame(all_transactions)
    
    # Add derived features
    df['hour'] = df['timestamp'].dt.hour
    df['day_of_week'] = df['timestamp'].dt.dayofweek
    df['is_weekend'] = (df['day_of_week'] >= 5).astype(int)
    df['is_night'] = ((df['hour'] < 6) | (df['hour'] > 22)).astype(int)
    df['amount_log'] = np.log1p(df['amount'])
    
    # Add location risk score
    location_risk = {
        'USA': 0.1, 'UK': 0.2, 'Canada': 0.1, 'Germany': 0.2,
        'France': 0.2, 'Australia': 0.1, 'Nigeria': 0.9, 'Russia': 0.8,
        'Ukraine': 0.7, 'North Korea': 1.0, 'Iran': 1.0, 'Other': 0.5
    }
    df['location_risk'] = df['location'].map(location_risk)
    
    # Save to CSV
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    
    # Print statistics
    print(f"\n✅ Data generation complete!")
    print(f"📊 Dataset shape: {df.shape}")
    print(f"💰 Total transactions: {len(df):,}")
    print(f"⚠️  Fraudulent transactions: {df['is_fraud'].sum():,} ({df['is_fraud'].mean()*100:.2f}%)")
    print(f"💵 Average amount (normal): ${df[df['is_fraud']==0]['amount'].mean():.2f}")
    print(f"💵 Average amount (fraud): ${df[df['is_fraud']==1]['amount'].mean():.2f}")
    print(f"📍 Top 5 locations: {df['location'].value_counts().head(5).to_dict()}")
    print(f"📁 Data saved to: {output_path}")
    
    return df

def generate_sample_transactions_json(n_transactions: int = 100, output_path: str = "../data/raw/sample_transactions.json"):
    """
    Generate sample transactions in JSON format for API testing
    """
    import json
    
    df = generate_synthetic_transactions(n_transactions, fraud_ratio=0.1, output_path=None)
    
    # Convert to JSON-friendly format
    transactions = []
    for _, row in df.iterrows():
        tx = {
            'transaction_id': row['transaction_id'],
            'amount': row['amount'],
            'transaction_type': row['transaction_type'],
            'location': row['location'],
            'device_id': row['device_id'],
            'ip_address': row['ip_address'],
            'user_id': row['user_id'],
            'timestamp': row['timestamp'].isoformat(),
            'payment_method': row['payment_method'],
            'merchant_category': row['merchant_category']
        }
        transactions.append(tx)
    
    # Save to JSON
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w') as f:
        json.dump(transactions, f, indent=2)
    
    print(f"📁 Sample transactions saved to: {output_path}")
    return transactions

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate synthetic transaction data")
    parser.add_argument("--n", type=int, default=10000, help="Number of transactions to generate")
    parser.add_argument("--fraud-ratio", type=float, default=0.05, help="Fraud ratio (0-1)")
    parser.add_argument("--output", type=str, default="../data/raw/transactions.csv", help="Output file path")
    parser.add_argument("--json", action="store_true", help="Also generate JSON format")
    
    args = parser.parse_args()
    
    # Generate CSV data
    df = generate_synthetic_transactions(
        n_transactions=args.n,
        fraud_ratio=args.fraud_ratio,
        output_path=args.output
    )
    
    # Generate JSON sample if requested
    if args.json:
        generate_sample_transactions_json(n_transactions=min(100, args.n))
    
    print("\n✅ Synthetic data generation completed successfully!")