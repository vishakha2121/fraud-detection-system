/**
 * Format currency amount
 */
export const formatCurrency = (amount, currency = 'USD') => {
  const symbols = {
    USD: '$',
    EUR: '€',
    GBP: '£',
    INR: '₹',
    JPY: '¥'
  };
  
  const symbol = symbols[currency] || '$';
  return `${symbol}${amount.toLocaleString(undefined, {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2
  })}`;
};

/**
 * Format number with commas
 */
export const formatNumber = (num) => {
  return num?.toLocaleString() || '0';
};

/**
 * Format percentage
 */
export const formatPercentage = (value, decimals = 1) => {
  return `${(value * 100).toFixed(decimals)}%`;
};

/**
 * Format date to readable string
 */
export const formatDate = (date, format = 'full') => {
  if (!date) return 'N/A';
  
  const d = new Date(date);
  const formats = {
    full: d.toLocaleString(),
    date: d.toLocaleDateString(),
    time: d.toLocaleTimeString(),
    short: `${d.getMonth() + 1}/${d.getDate()}/${d.getFullYear()}`,
    relative: getRelativeTime(d)
  };
  
  return formats[format] || formats.full;
};

/**
 * Get relative time (e.g., "2 hours ago")
 */
export const getRelativeTime = (date) => {
  const now = new Date();
  const diffSeconds = Math.floor((now - date) / 1000);
  
  if (diffSeconds < 60) return `${diffSeconds} seconds ago`;
  if (diffSeconds < 3600) return `${Math.floor(diffSeconds / 60)} minutes ago`;
  if (diffSeconds < 86400) return `${Math.floor(diffSeconds / 3600)} hours ago`;
  if (diffSeconds < 604800) return `${Math.floor(diffSeconds / 86400)} days ago`;
  
  return date.toLocaleDateString();
};

/**
 * Format risk score with color class
 */
export const formatRiskScore = (score) => {
  const percentage = (score * 100).toFixed(0);
  let colorClass = 'text-green-600';
  
  if (score > 0.7) colorClass = 'text-red-600';
  else if (score > 0.4) colorClass = 'text-yellow-600';
  
  return { text: `${percentage}%`, colorClass };
};

/**
 * Get risk level text and color
 */
export const getRiskLevel = (score) => {
  if (score > 0.7) return { text: 'High', color: 'red', bg: 'bg-red-100 text-red-700' };
  if (score > 0.4) return { text: 'Medium', color: 'yellow', bg: 'bg-yellow-100 text-yellow-700' };
  if (score > 0.2) return { text: 'Low', color: 'green', bg: 'bg-green-100 text-green-700' };
  return { text: 'Minimal', color: 'gray', bg: 'bg-gray-100 text-gray-700' };
};

/**
 * Truncate text with ellipsis
 */
export const truncateText = (text, maxLength = 50) => {
  if (!text || text.length <= maxLength) return text;
  return `${text.slice(0, maxLength)}...`;
};

/**
 * Mask sensitive data (e.g., card numbers)
 */
export const maskSensitive = (data, visibleChars = 4, maskChar = '*') => {
  if (!data) return '';
  if (data.length <= visibleChars) return maskChar.repeat(data.length);
  
  const visible = data.slice(-visibleChars);
  const masked = maskChar.repeat(data.length - visibleChars);
  return masked + visible;
};

/**
 * Format transaction ID for display
 */
export const formatTransactionId = (id) => {
  if (!id) return 'N/A';
  if (id.length <= 16) return id;
  return `${id.slice(0, 8)}...${id.slice(-8)}`;
};

/**
 * Format IP address
 */
export const formatIP = (ip) => {
  if (!ip) return 'N/A';
  // Mask last octet for privacy
  const parts = ip.split('.');
  if (parts.length === 4) {
    return `${parts[0]}.${parts[1]}.${parts[2]}.xxx`;
  }
  return ip;
};

/**
 * Format file size
 */
export const formatFileSize = (bytes) => {
  if (bytes === 0) return '0 Bytes';
  const k = 1024;
  const sizes = ['Bytes', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
};

/**
 * Format phone number
 */
export const formatPhoneNumber = (phone) => {
  if (!phone) return '';
  const cleaned = phone.replace(/\D/g, '');
  if (cleaned.length === 10) {
    return `(${cleaned.slice(0, 3)}) ${cleaned.slice(3, 6)}-${cleaned.slice(6)}`;
  }
  return phone;
};