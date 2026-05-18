// API Constants
export const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';
export const WS_BASE_URL = process.env.REACT_APP_WS_URL || 'ws://localhost:8000';

// Transaction Types
export const TRANSACTION_TYPES = {
  ONLINE: 'online',
  IN_STORE: 'in_store',
  ATM: 'atm',
  WIRE_TRANSFER: 'wire_transfer'
};

// Payment Methods
export const PAYMENT_METHODS = {
  CREDIT_CARD: 'credit_card',
  DEBIT_CARD: 'debit_card',
  PAYPAL: 'paypal',
  CRYPTO: 'crypto',
  BANK_TRANSFER: 'bank_transfer'
};

// Risk Levels
export const RISK_LEVELS = {
  MINIMAL: 'minimal',
  LOW: 'low',
  MEDIUM: 'medium',
  HIGH: 'high'
};

// Alert Severity
export const ALERT_SEVERITY = {
  HIGH: 'high',
  MEDIUM: 'medium',
  LOW: 'low'
};

// Alert Status
export const ALERT_STATUS = {
  PENDING: 'pending',
  ACKNOWLEDGED: 'acknowledged',
  RESOLVED: 'resolved',
  DISMISSED: 'dismissed'
};

// Risk Score Thresholds
export const RISK_THRESHOLDS = {
  HIGH: 0.7,
  MEDIUM: 0.4,
  LOW: 0.2
};

// Chart Colors
export const CHART_COLORS = {
  PRIMARY: '#3b82f6',
  SUCCESS: '#10b981',
  DANGER: '#ef4444',
  WARNING: '#f59e0b',
  INFO: '#06b6d4',
  PURPLE: '#8b5cf6',
  PINK: '#ec4899',
  GRAY: '#6b7280'
};

// Pagination Defaults
export const DEFAULT_PAGE_SIZE = 20;
export const DEFAULT_PAGE = 1;

// Date Formats
export const DATE_FORMATS = {
  FULL: 'YYYY-MM-DD HH:mm:ss',
  DATE_ONLY: 'YYYY-MM-DD',
  TIME_ONLY: 'HH:mm:ss',
  DISPLAY: 'MMM DD, YYYY HH:mm'
};

// Chart Refresh Intervals (ms)
export const CHART_REFRESH_INTERVAL = 30000; // 30 seconds
export const ALERT_REFRESH_INTERVAL = 10000; // 10 seconds
export const STATS_REFRESH_INTERVAL = 15000; // 15 seconds

// WebSocket Events
export const WS_EVENTS = {
  CONNECTED: 'connected',
  DISCONNECTED: 'disconnected',
  ALERT: 'alert',
  STATS: 'stats',
  TRANSACTION: 'transaction',
  PONG: 'pong'
};

// Local Storage Keys
export const STORAGE_KEYS = {
  THEME: 'app_theme',
  SETTINGS: 'app_settings',
  AUTH_TOKEN: 'auth_token',
  USER_PREFERENCES: 'user_preferences'
};

// Route Paths
export const ROUTES = {
  HOME: '/',
  DASHBOARD: '/dashboard',
  TRANSACTIONS: '/transactions',
  ALERTS: '/alerts',
  ANALYTICS: '/analytics',
  MODEL_MONITOR: '/model-monitor',
  SETTINGS: '/settings'
};

// Error Messages
export const ERROR_MESSAGES = {
  NETWORK_ERROR: 'Network error. Please check your connection.',
  SERVER_ERROR: 'Server error. Please try again later.',
  UNAUTHORIZED: 'Unauthorized access. Please login.',
  NOT_FOUND: 'Resource not found.',
  VALIDATION_ERROR: 'Please check your input and try again.',
  RATE_LIMIT: 'Too many requests. Please wait a moment.'
};

// Success Messages
export const SUCCESS_MESSAGES = {
  ALERT_RESOLVED: 'Alert resolved successfully',
  ALERT_ACKNOWLEDGED: 'Alert acknowledged',
  SETTINGS_SAVED: 'Settings saved successfully',
  MODEL_RETRAINED: 'Model retrained successfully'
};

// High Risk Locations
export const HIGH_RISK_LOCATIONS = [
  'Nigeria', 'Russia', 'North Korea', 'Syria', 'Iran', 'Ukraine'
];

// High Risk Merchant Categories
export const HIGH_RISK_MERCHANTS = [
  'gambling', 'adult', 'crypto', 'darknet', 'cashout'
];