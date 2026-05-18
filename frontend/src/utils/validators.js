/**
 * Validate email address
 */
export const isValidEmail = (email) => {
  const regex = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/;
  return regex.test(email);
};

/**
 * Validate amount
 */
export const isValidAmount = (amount) => {
  const num = parseFloat(amount);
  return !isNaN(num) && num > 0 && num <= 1000000;
};

/**
 * Validate transaction type
 */
export const isValidTransactionType = (type) => {
  const validTypes = ['online', 'in_store', 'atm', 'wire_transfer'];
  return validTypes.includes(type);
};

/**
 * Validate IP address
 */
export const isValidIP = (ip) => {
  const regex = /^(\d{1,3}\.){3}\d{1,3}$/;
  if (!regex.test(ip)) return false;
  
  const parts = ip.split('.');
  return parts.every(part => {
    const num = parseInt(part, 10);
    return num >= 0 && num <= 255;
  });
};

/**
 * Validate transaction object
 */
export const validateTransaction = (transaction) => {
  const errors = [];
  
  if (!transaction.amount) {
    errors.push('Amount is required');
  } else if (!isValidAmount(transaction.amount)) {
    errors.push('Amount must be between 0 and 1,000,000');
  }
  
  if (!transaction.transaction_type) {
    errors.push('Transaction type is required');
  } else if (!isValidTransactionType(transaction.transaction_type)) {
    errors.push('Invalid transaction type');
  }
  
  if (transaction.ip_address && !isValidIP(transaction.ip_address)) {
    errors.push('Invalid IP address format');
  }
  
  if (transaction.email && !isValidEmail(transaction.email)) {
    errors.push('Invalid email format');
  }
  
  return {
    isValid: errors.length === 0,
    errors
  };
};

/**
 * Validate date range
 */
export const isValidDateRange = (startDate, endDate) => {
  if (!startDate || !endDate) return true;
  
  const start = new Date(startDate);
  const end = new Date(endDate);
  
  return start <= end;
};

/**
 * Validate risk score
 */
export const isValidRiskScore = (score) => {
  const num = parseFloat(score);
  return !isNaN(num) && num >= 0 && num <= 1;
};

/**
 * Validate alert ID
 */
export const isValidAlertId = (id) => {
  return id && /^ALT_\d{14}_[A-Z0-9]{6}$/.test(id);
};

/**
 * Validate transaction ID
 */
export const isValidTransactionId = (id) => {
  return id && /^TXN_\d{14}_[A-Z0-9]{8}$/.test(id);
};

/**
 * Validate password strength
 */
export const getPasswordStrength = (password) => {
  let score = 0;
  
  if (!password) return { score: 0, text: 'Very Weak', color: 'red' };
  
  if (password.length >= 8) score++;
  if (password.length >= 12) score++;
  if (/[A-Z]/.test(password)) score++;
  if (/[0-9]/.test(password)) score++;
  if (/[^A-Za-z0-9]/.test(password)) score++;
  
  const strengths = [
    { score: 0, text: 'Very Weak', color: 'red' },
    { score: 1, text: 'Weak', color: 'orange' },
    { score: 2, text: 'Fair', color: 'yellow' },
    { score: 3, text: 'Good', color: 'blue' },
    { score: 4, text: 'Strong', color: 'green' },
    { score: 5, text: 'Very Strong', color: 'green' }
  ];
  
  return strengths[Math.min(score, 5)];
};

/**
 * Validate URL
 */
export const isValidUrl = (url) => {
  try {
    new URL(url);
    return true;
  } catch {
    return false;
  }
};

/**
 * Validate phone number
 */
export const isValidPhoneNumber = (phone) => {
  const cleaned = phone.replace(/\D/g, '');
  return cleaned.length >= 10 && cleaned.length <= 15;
};

/**
 * Validate required fields
 */
export const validateRequired = (data, requiredFields) => {
  const missing = [];
  
  for (const field of requiredFields) {
    if (!data[field] && data[field] !== 0) {
      missing.push(field);
    }
  }
  
  return {
    isValid: missing.length === 0,
    missing
  };
};