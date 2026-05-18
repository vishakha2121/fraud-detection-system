import api from './api';

class TransactionService {
  async getTransactions(filters = {}) {
    try {
      const response = await api.getTransactions(filters);
      return response.data;
    } catch (error) {
      console.error('Error fetching transactions:', error);
      throw error;
    }
  }

  async getTransactionById(id) {
    try {
      const response = await api.getTransaction(id);
      return response.data;
    } catch (error) {
      console.error(`Error fetching transaction ${id}:`, error);
      throw error;
    }
  }

  async scoreTransaction(transactionData) {
    try {
      const response = await api.scoreTransaction(transactionData);
      return response.data;
    } catch (error) {
      console.error('Error scoring transaction:', error);
      throw error;
    }
  }

  async batchScoreTransactions(transactions) {
    try {
      const response = await api.batchScoreTransactions(transactions);
      return response.data;
    } catch (error) {
      console.error('Error batch scoring transactions:', error);
      throw error;
    }
  }

  async getTransactionStats(days = 7) {
    try {
      const response = await api.get('/transactions/stats/summary', { days });
      return response.data;
    } catch (error) {
      console.error('Error fetching transaction stats:', error);
      throw error;
    }
  }

  async flagTransaction(transactionId, isFraud) {
    try {
      const response = await api.post(`/transactions/${transactionId}/flag`, { is_fraud: isFraud });
      return response.data;
    } catch (error) {
      console.error('Error flagging transaction:', error);
      throw error;
    }
  }

  async getTransactionExplanation(transactionId) {
    try {
      const response = await api.getExplanation(transactionId);
      return response.data;
    } catch (error) {
      console.error('Error fetching transaction explanation:', error);
      throw error;
    }
  }

  async getRiskFactors(transactionId) {
    try {
      const response = await api.get(`/transactions/${transactionId}/risk-factors`);
      return response.data;
    } catch (error) {
      console.error('Error fetching risk factors:', error);
      throw error;
    }
  }

  async getTransactionTrends(days = 7) {
    try {
      const response = await api.get('/dashboard/charts/transaction-trend', { days });
      return response.data;
    } catch (error) {
      console.error('Error fetching transaction trends:', error);
      throw error;
    }
  }

  async getRiskDistribution() {
    try {
      const response = await api.get('/dashboard/charts/risk-distribution');
      return response.data;
    } catch (error) {
      console.error('Error fetching risk distribution:', error);
      throw error;
    }
  }
}

export const transactionService = new TransactionService();
export default transactionService;