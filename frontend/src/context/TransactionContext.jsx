import React, { createContext, useContext, useReducer, useEffect } from 'react';
import { transactionService } from '../services/transactionService';

// Action types
const ACTIONS = {
  SET_TRANSACTIONS: 'SET_TRANSACTIONS',
  ADD_TRANSACTION: 'ADD_TRANSACTION',
  UPDATE_TRANSACTION: 'UPDATE_TRANSACTION',
  SET_STATS: 'SET_STATS',
  SET_LOADING: 'SET_LOADING',
  SET_FILTERS: 'SET_FILTERS',
  SET_PAGINATION: 'SET_PAGINATION'
};

// Initial state
const initialState = {
  transactions: [],
  stats: null,
  loading: true,
  filters: {
    startDate: '',
    endDate: '',
    minAmount: '',
    maxAmount: '',
    riskLevel: '',
    transactionType: ''
  },
  pagination: {
    page: 1,
    limit: 20,
    total: 0,
    totalPages: 0
  }
};

// Reducer
const transactionReducer = (state, action) => {
  switch (action.type) {
    case ACTIONS.SET_TRANSACTIONS:
      return { ...state, transactions: action.payload };
    case ACTIONS.ADD_TRANSACTION:
      return { ...state, transactions: [action.payload, ...state.transactions] };
    case ACTIONS.UPDATE_TRANSACTION:
      return {
        ...state,
        transactions: state.transactions.map(tx =>
          tx.id === action.payload.id ? { ...tx, ...action.payload } : tx
        )
      };
    case ACTIONS.SET_STATS:
      return { ...state, stats: action.payload };
    case ACTIONS.SET_LOADING:
      return { ...state, loading: action.payload };
    case ACTIONS.SET_FILTERS:
      return { ...state, filters: { ...state.filters, ...action.payload } };
    case ACTIONS.SET_PAGINATION:
      return { ...state, pagination: { ...state.pagination, ...action.payload } };
    default:
      return state;
  }
};

// Context
const TransactionContext = createContext();

// Provider component
export const TransactionProvider = ({ children }) => {
  const [state, dispatch] = useReducer(transactionReducer, initialState);

  // Fetch transactions on mount and when filters/pagination change
  useEffect(() => {
    fetchTransactions();
  }, [state.filters, state.pagination.page]);

  const fetchTransactions = async () => {
    dispatch({ type: ACTIONS.SET_LOADING, payload: true });
    try {
      const params = {
        ...state.filters,
        skip: (state.pagination.page - 1) * state.pagination.limit,
        limit: state.pagination.limit
      };
      
      const data = await transactionService.getTransactions(params);
      dispatch({ type: ACTIONS.SET_TRANSACTIONS, payload: data });
      
      // Update pagination
      dispatch({
        type: ACTIONS.SET_PAGINATION,
        payload: {
          total: data.length > 0 ? 1000 : 0, // Mock total
          totalPages: Math.ceil(1000 / state.pagination.limit)
        }
      });
    } catch (error) {
      console.error('Error fetching transactions:', error);
    } finally {
      dispatch({ type: ACTIONS.SET_LOADING, payload: false });
    }
  };

  const fetchStats = async () => {
    try {
      const data = await transactionService.getTransactionStats();
      if (data.success) {
        dispatch({ type: ACTIONS.SET_STATS, payload: data.data });
      }
    } catch (error) {
      console.error('Error fetching transaction stats:', error);
    }
  };

  const scoreTransaction = async (transactionData) => {
    try {
      const result = await transactionService.scoreTransaction(transactionData);
      dispatch({ type: ACTIONS.ADD_TRANSACTION, payload: result });
      await fetchStats();
      return result;
    } catch (error) {
      console.error('Error scoring transaction:', error);
      throw error;
    }
  };

  const setFilters = (filters) => {
    dispatch({ type: ACTIONS.SET_FILTERS, payload: filters });
    dispatch({ type: ACTIONS.SET_PAGINATION, payload: { page: 1 } });
  };

  const setPage = (page) => {
    dispatch({ type: ACTIONS.SET_PAGINATION, payload: { page } });
  };

  const clearFilters = () => {
    dispatch({
      type: ACTIONS.SET_FILTERS,
      payload: {
        startDate: '',
        endDate: '',
        minAmount: '',
        maxAmount: '',
        riskLevel: '',
        transactionType: ''
      }
    });
  };

  const getTransactionById = (id) => {
    return state.transactions.find(tx => tx.id === parseInt(id));
  };

  const getHighRiskTransactions = () => {
    return state.transactions.filter(tx => tx.risk_score > 0.7);
  };

  const getFraudulentTransactions = () => {
    return state.transactions.filter(tx => tx.is_fraud);
  };

  const getTotalVolume = () => {
    return state.transactions.reduce((sum, tx) => sum + tx.amount, 0);
  };

  return (
    <TransactionContext.Provider value={{
      ...state,
      fetchTransactions,
      fetchStats,
      scoreTransaction,
      setFilters,
      setPage,
      clearFilters,
      getTransactionById,
      getHighRiskTransactions,
      getFraudulentTransactions,
      getTotalVolume
    }}>
      {children}
    </TransactionContext.Provider>
  );
};

// Custom hook
export const useTransactionContext = () => {
  const context = useContext(TransactionContext);
  if (!context) {
    throw new Error('useTransactionContext must be used within TransactionProvider');
  }
  return context;
};