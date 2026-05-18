import React, { createContext, useContext, useReducer, useEffect } from 'react';
import { alertService } from '../services/alertService';
import { useWebSocket } from '../hooks/useWebSocket';

// Action types
const ACTIONS = {
  SET_ALERTS: 'SET_ALERTS',
  ADD_ALERT: 'ADD_ALERT',
  UPDATE_ALERT: 'UPDATE_ALERT',
  REMOVE_ALERT: 'REMOVE_ALERT',
  SET_STATS: 'SET_STATS',
  SET_LOADING: 'SET_LOADING',
  SET_FILTERS: 'SET_FILTERS'
};

// Initial state
const initialState = {
  alerts: [],
  stats: null,
  loading: true,
  filters: {
    severity: '',
    status: '',
    search: ''
  }
};

// Reducer
const alertReducer = (state, action) => {
  switch (action.type) {
    case ACTIONS.SET_ALERTS:
      return { ...state, alerts: action.payload };
    case ACTIONS.ADD_ALERT:
      return { ...state, alerts: [action.payload, ...state.alerts] };
    case ACTIONS.UPDATE_ALERT:
      return {
        ...state,
        alerts: state.alerts.map(alert =>
          alert.id === action.payload.id ? { ...alert, ...action.payload } : alert
        )
      };
    case ACTIONS.REMOVE_ALERT:
      return {
        ...state,
        alerts: state.alerts.filter(alert => alert.id !== action.payload)
      };
    case ACTIONS.SET_STATS:
      return { ...state, stats: action.payload };
    case ACTIONS.SET_LOADING:
      return { ...state, loading: action.payload };
    case ACTIONS.SET_FILTERS:
      return { ...state, filters: { ...state.filters, ...action.payload } };
    default:
      return state;
  }
};

// Context
const AlertContext = createContext();

// Provider component
export const AlertProvider = ({ children }) => {
  const [state, dispatch] = useReducer(alertReducer, initialState);
  const { lastMessage, isConnected } = useWebSocket('/ws/alerts');

  // Fetch initial alerts
  useEffect(() => {
    fetchAlerts();
    fetchStats();
  }, []);

  // Handle real-time alerts
  useEffect(() => {
    if (lastMessage && lastMessage.type === 'alert') {
      dispatch({ type: ACTIONS.ADD_ALERT, payload: lastMessage.data });
      fetchStats();
    }
  }, [lastMessage]);

  const fetchAlerts = async () => {
    dispatch({ type: ACTIONS.SET_LOADING, payload: true });
    try {
      const data = await alertService.getAlerts(state.filters);
      dispatch({ type: ACTIONS.SET_ALERTS, payload: data });
    } catch (error) {
      console.error('Error fetching alerts:', error);
    } finally {
      dispatch({ type: ACTIONS.SET_LOADING, payload: false });
    }
  };

  const fetchStats = async () => {
    try {
      const data = await alertService.getAlertStats();
      if (data.success) {
        dispatch({ type: ACTIONS.SET_STATS, payload: data.data });
      }
    } catch (error) {
      console.error('Error fetching stats:', error);
    }
  };

  const resolveAlert = async (alertId, resolutionNote = '') => {
    try {
      await alertService.resolveAlert(alertId, resolutionNote);
      dispatch({ type: ACTIONS.UPDATE_ALERT, payload: { id: alertId, status: 'resolved' } });
      await fetchStats();
      return true;
    } catch (error) {
      console.error('Error resolving alert:', error);
      return false;
    }
  };

  const acknowledgeAlert = async (alertId) => {
    try {
      await alertService.acknowledgeAlert(alertId);
      dispatch({ type: ACTIONS.UPDATE_ALERT, payload: { id: alertId, status: 'acknowledged' } });
      await fetchStats();
      return true;
    } catch (error) {
      console.error('Error acknowledging alert:', error);
      return false;
    }
  };

  const setFilters = (filters) => {
    dispatch({ type: ACTIONS.SET_FILTERS, payload: filters });
    fetchAlerts();
  };

  const getFilteredAlerts = () => {
    let filtered = [...state.alerts];
    
    if (state.filters.severity) {
      filtered = filtered.filter(a => a.severity === state.filters.severity);
    }
    
    if (state.filters.status) {
      filtered = filtered.filter(a => a.status === state.filters.status);
    }
    
    if (state.filters.search) {
      const searchLower = state.filters.search.toLowerCase();
      filtered = filtered.filter(a =>
        a.message?.toLowerCase().includes(searchLower) ||
        a.transaction_id?.toLowerCase().includes(searchLower)
      );
    }
    
    return filtered;
  };

  return (
    <AlertContext.Provider value={{
      ...state,
      filteredAlerts: getFilteredAlerts(),
      isConnected,
      fetchAlerts,
      fetchStats,
      resolveAlert,
      acknowledgeAlert,
      setFilters
    }}>
      {children}
    </AlertContext.Provider>
  );
};

// Custom hook
export const useAlertContext = () => {
  const context = useContext(AlertContext);
  if (!context) {
    throw new Error('useAlertContext must be used within AlertProvider');
  }
  return context;
};