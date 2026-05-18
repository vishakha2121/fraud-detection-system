"""
Helper Functions - Utility helper functions
"""

import hashlib
import secrets
import re
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
import random
import string

def hash_password(password: str) -> str:
    """
    Hash a password using SHA-256
    """
    salt = secrets.token_hex(16)
    hash_obj = hashlib.sha256((password + salt).encode())
    return f"{salt}:{hash_obj.hexdigest()}"

def verify_password(password: str, hashed: str) -> bool:
    """
    Verify a password against its hash
    """
    try:
        salt, original_hash = hashed.split(":")
        hash_obj = hashlib.sha256((password + salt).encode())
        return hash_obj.hexdigest() == original_hash
    except:
        return False

def generate_transaction_id() -> str:
    """
    Generate a unique transaction ID
    """
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    random_part = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
    return f"TXN_{timestamp}_{random_part}"

def generate_alert_id() -> str:
    """
    Generate a unique alert ID
    """
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    random_part = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return f"ALT_{timestamp}_{random_part}"

def calculate_risk_level(risk_score: float) -> str:
    """
    Calculate risk level from risk score
    """
    if risk_score >= 0.8:
        return "high"
    elif risk_score >= 0.6:
        return "medium"
    elif risk_score >= 0.3:
        return "low"
    else:
        return "minimal"

def format_currency(amount: float, currency: str = "USD") -> str:
    """
    Format amount as currency
    """
    symbols = {
        "USD": "$",
        "EUR": "€",
        "GBP": "£",
        "INR": "₹",
        "JPY": "¥"
    }
    symbol = symbols.get(currency, "$")
    return f"{symbol}{amount:,.2f}"

def mask_sensitive_data(data: str, visible_chars: int = 4, mask_char: str = "*") -> str:
    """
    Mask sensitive data like credit card numbers
    """
    if not data or len(data) <= visible_chars:
        return mask_char * len(data) if data else ""
    
    visible = data[-visible_chars:]
    masked_length = len(data) - visible_chars
    return mask_char * masked_length + visible

def validate_transaction(transaction: Dict[str, Any]) -> tuple:
    """
    Validate transaction data
    """
    errors = []
    
    # Check required fields
    required_fields = ['amount', 'transaction_type']
    for field in required_fields:
        if field not in transaction:
            errors.append(f"Missing required field: {field}")
    
    # Validate amount
    amount = transaction.get('amount')
    if amount is not None:
        try:
            amount = float(amount)
            if amount <= 0:
                errors.append("Amount must be greater than 0")
            if amount > 1000000:
                errors.append("Amount exceeds maximum limit")
        except (ValueError, TypeError):
            errors.append("Amount must be a number")
    
    # Validate transaction type
    tx_type = transaction.get('transaction_type')
    valid_types = ['online', 'in_store', 'atm', 'wire_transfer']
    if tx_type and tx_type not in valid_types:
        errors.append(f"Invalid transaction type. Must be one of: {valid_types}")
    
    # Validate email if present
    email = transaction.get('email')
    if email and not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
        errors.append("Invalid email format")
    
    return len(errors) == 0, errors

def parse_timestamp(timestamp_str: str) -> Optional[datetime]:
    """
    Parse timestamp string to datetime
    """
    formats = [
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%dT%H:%M:%S.%f",
        "%Y-%m-%d",
        "%d/%m/%Y %H:%M:%S",
        "%m/%d/%Y %H:%M:%S"
    ]
    
    for fmt in formats:
        try:
            return datetime.strptime(timestamp_str, fmt)
        except ValueError:
            continue
    
    return None

def generate_random_amount(min_amount: float = 10, max_amount: float = 5000) -> float:
    """
    Generate random transaction amount
    """
    return round(random.uniform(min_amount, max_amount), 2)

def calculate_time_diff(start_time: datetime, end_time: datetime) -> Dict[str, float]:
    """
    Calculate time difference in various units
    """
    diff = end_time - start_time
    return {
        'seconds': diff.total_seconds(),
        'minutes': diff.total_seconds() / 60,
        'hours': diff.total_seconds() / 3600,
        'days': diff.days
    }

def is_business_hour(dt: datetime) -> bool:
    """
    Check if datetime is during business hours (9 AM - 5 PM)
    """
    return 9 <= dt.hour < 17

def is_weekend(dt: datetime) -> bool:
    """
    Check if datetime is on weekend
    """
    return dt.weekday() >= 5

def get_ip_risk_score(ip_address: str) -> float:
    """
    Calculate risk score based on IP address
    """
    # This would integrate with IP reputation service
    # Simplified version for practice
    if not ip_address:
        return 0.0
    
    # Private IPs are lower risk
    if ip_address.startswith(('10.', '192.168.', '172.')):
        return 0.1
    
    # Suspicious patterns
    suspicious_patterns = ['vpn', 'proxy', 'tor', 'anonymous']
    for pattern in suspicious_patterns:
        if pattern in ip_address.lower():
            return 0.7
    
    return 0.3

def get_device_risk_score(device_id: str, known_devices: list) -> float:
    """
    Calculate risk score based on device
    """
    if not device_id:
        return 0.5
    
    if device_id in known_devices:
        return 0.1
    else:
        return 0.6

def truncate_string(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """
    Truncate string to maximum length
    """
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix

def safe_get(data: Dict, key: str, default: Any = None) -> Any:
    """
    Safely get value from dictionary with dot notation support
    """
    keys = key.split('.')
    current = data
    for k in keys:
        if isinstance(current, dict):
            current = current.get(k)
            if current is None:
                return default
        else:
            return default
    return current

def merge_dicts(dict1: Dict, dict2: Dict) -> Dict:
    """
    Recursively merge two dictionaries
    """
    result = dict1.copy()
    for key, value in dict2.items():
        if key in result and isinstance(result[key], dict) and isinstance(value, dict):
            result[key] = merge_dicts(result[key], value)
        else:
            result[key] = value
    return result

def chunk_list(lst: list, chunk_size: int) -> list:
    """
    Split list into chunks of specified size
    """
    return [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]

def retry_on_failure(func, max_retries: int = 3, delay: float = 1.0):
    """
    Decorator to retry function on failure
    """
    def wrapper(*args, **kwargs):
        for attempt in range(max_retries):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                if attempt == max_retries - 1:
                    raise
                import time
                time.sleep(delay * (attempt + 1))
        return None
    return wrapper