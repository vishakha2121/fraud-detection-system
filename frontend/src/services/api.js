import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';

// Create axios instance
const axiosInstance = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  }
});

// Request interceptor
axiosInstance.interceptors.request.use(
  (config) => {
    // Add auth token if exists
    const token = localStorage.getItem('auth_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    
    // Add timestamp to prevent caching
    if (config.method === 'get') {
      config.params = {
        ...config.params,
        _t: Date.now()
      };
    }
    
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor
axiosInstance.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    if (error.response) {
      // Handle specific error codes
      switch (error.response.status) {
        case 401:
          // Unauthorized - redirect to login
          localStorage.removeItem('auth_token');
          window.location.href = '/login';
          break;
        case 403:
          console.error('Forbidden access');
          break;
        case 404:
          console.error('Resource not found');
          break;
        case 429:
          console.error('Rate limit exceeded');
          break;
        case 500:
          console.error('Server error');
          break;
        default:
          console.error('API Error:', error.response.data);
      }
    } else if (error.request) {
      console.error('Network error:', error.request);
    } else {
      console.error('Error:', error.message);
    }
    
    return Promise.reject(error);
  }
);

// API Service methods
export const api = {
  // Transactions
  getTransactions: (params) => axiosInstance.get('/transactions/', { params }),
  getTransaction: (id) => axiosInstance.get(`/transactions/${id}`),
  scoreTransaction: (data) => axiosInstance.post('/transactions/score', data),
  batchScoreTransactions: (data) => axiosInstance.post('/transactions/batch-score', data),
  
  // Alerts
  getAlerts: (params) => axiosInstance.get('/alerts/', { params }),
  getAlert: (id) => axiosInstance.get(`/alerts/${id}`),
  updateAlert: (id, data) => axiosInstance.put(`/alerts/${id}`, data),
  resolveAlert: (id) => axiosInstance.post(`/alerts/${id}/resolve`),
  acknowledgeAlert: (id) => axiosInstance.post(`/alerts/${id}/acknowledge`),
  
  // Dashboard
  getDashboardStats: () => axiosInstance.get('/dashboard/stats'),
  getDashboardCharts: (params) => axiosInstance.get('/dashboard/charts', { params }),
  
  // Model
  getModelInfo: () => axiosInstance.get('/model/info'),
  getModelMetrics: () => axiosInstance.get('/model/metrics'),
  retrainModel: () => axiosInstance.post('/model/retrain'),
  updateThreshold: (threshold) => axiosInstance.put('/model/threshold', { threshold_value: threshold }),
  getFeatureImportance: () => axiosInstance.get('/model/feature-importance'),
  getConfusionMatrix: () => axiosInstance.get('/model/confusion-matrix'),
  
  // Explainability
  getExplanation: (transactionId) => axiosInstance.get(`/explain/${transactionId}`),
  explainFeatures: (data) => axiosInstance.post('/explain/explain-features', data),
  
  // Health
  healthCheck: () => axiosInstance.get('/health'),
  
  // Generic methods
  get: (url, params) => axiosInstance.get(url, { params }),
  post: (url, data) => axiosInstance.post(url, data),
  put: (url, data) => axiosInstance.put(url, data),
  delete: (url) => axiosInstance.delete(url),
};

export default api;