import requests
import time
import random

BASE_URL = "http://localhost:8000/api"

print("=" * 50)
print("Testing Fraud Detection System")
print("=" * 50)

# Test 1: Health Check
print("\n1. Testing Health Check...")
response = requests.get(f"{BASE_URL}/health")
print(f"   Status: {response.json()['message']}")

# Test 2: Create Normal Transaction
print("\n2. Creating Normal Transaction...")
normal_tx = {
    "amount": 50.00,
    "transaction_type": "online",
    "location": "USA",
    "user_id": "normal_user"
}
response = requests.post(f"{BASE_URL}/transactions/score", json=normal_tx)
result = response.json()
print(f"   Risk Score: {result['risk_score']}")
print(f"   Is Fraud: {result['is_fraud']}")

# Test 3: Create Fraudulent Transaction
print("\n3. Creating Fraudulent Transaction...")
fraud_tx = {
    "amount": 25000.00,
    "transaction_type": "wire_transfer",
    "location": "Nigeria",
    "user_id": "suspicious_user"
}
response = requests.post(f"{BASE_URL}/transactions/score", json=fraud_tx)
result = response.json()
print(f"   Risk Score: {result['risk_score']}")
print(f"   Is Fraud: {result['is_fraud']}")
print(f"   Risk Level: {result['risk_level']}")

# Test 4: Get All Transactions
print("\n4. Fetching All Transactions...")
response = requests.get(f"{BASE_URL}/transactions/")
transactions = response.json()
print(f"   Total Transactions: {len(transactions)}")

# Test 5: Get Alerts
print("\n5. Fetching Alerts...")
response = requests.get(f"{BASE_URL}/alerts/")
alerts = response.json()
print(f"   Total Alerts: {len(alerts)}")

# Test 6: Get Dashboard Stats
print("\n6. Fetching Dashboard Stats...")
response = requests.get(f"{BASE_URL}/dashboard/stats")
if response.status_code == 200:
    stats = response.json()
    print(f"   Dashboard Stats: {stats['data']}")

print("\n" + "=" * 50)
print("✅ Testing Complete!")
print("=" * 50)
print("\nNow check your browser at http://localhost:3000")
print("- Go to Transactions page to see your data")
print("- Go to Alerts page to see fraud alerts")
print("- Go to Dashboard to see updated stats")