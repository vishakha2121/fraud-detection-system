import React, { useState, useEffect } from 'react';
import TransactionTable from '../components/Transactions/TransactionTable';
import TransactionDetails from '../components/Transactions/TransactionDetails';
import { api } from '../services/api';

const Transactions = () => {
  const [transactions, setTransactions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedTransaction, setSelectedTransaction] = useState(null);
  const [showDetails, setShowDetails] = useState(false);

  useEffect(() => {
    fetchTransactions();
  }, []);

  const fetchTransactions = async () => {
    setLoading(true);
    try {
      const response = await api.get('/transactions/?limit=100');
      setTransactions(response.data);
    } catch (error) {
      console.error('Error fetching transactions:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleViewDetails = (transaction) => {
    setSelectedTransaction(transaction);
    setShowDetails(true);
  };

  const handleScoreTransaction = async (transactionData) => {
    try {
      const response = await api.post('/transactions/score', transactionData);
      if (response.data) {
        await fetchTransactions();
      }
      return response.data;
    } catch (error) {
      console.error('Error scoring transaction:', error);
      throw error;
    }
  };

  const handleExport = () => {
    const csv = convertToCSV(transactions);
    const blob = new Blob([csv], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `transactions_${new Date().toISOString()}.csv`;
    a.click();
    window.URL.revokeObjectURL(url);
  };

  const convertToCSV = (data) => {
    if (!data.length) return '';
    const headers = ['Transaction ID', 'Amount', 'Type', 'Risk Score', 'Is Fraud', 'Timestamp'];
    const rows = data.map(t => [
      t.transaction_id,
      t.amount,
      t.transaction_type,
      t.risk_score,
      t.is_fraud ? 'Yes' : 'No',
      new Date(t.timestamp).toLocaleString()
    ]);
    return [headers, ...rows].map(row => row.join(',')).join('\n');
  };

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-bold text-gray-800 dark:text-white">Transactions</h1>
          <p className="text-gray-500 dark:text-gray-400">View and analyze all transactions</p>
        </div>
        <div className="flex gap-3">
          <button
            onClick={handleExport}
            className="px-4 py-2 border rounded-lg hover:bg-gray-50 dark:hover:bg-gray-800 transition-colors"
          >
            <i className="fas fa-download mr-2"></i>
            Export CSV
          </button>
          <button
            onClick={fetchTransactions}
            className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors"
          >
            <i className="fas fa-sync-alt mr-2"></i>
            Refresh
          </button>
        </div>
      </div>

      {/* Stats Summary */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="card text-center">
          <p className="text-2xl font-bold">{transactions.length}</p>
          <p className="text-sm text-gray-500">Total Transactions</p>
        </div>
        <div className="card text-center">
          <p className="text-2xl font-bold text-red-600">
            {transactions.filter(t => t.is_fraud).length}
          </p>
          <p className="text-sm text-gray-500">Fraudulent</p>
        </div>
        <div className="card text-center">
          <p className="text-2xl font-bold text-yellow-600">
            {transactions.filter(t => t.risk_score > 0.7).length}
          </p>
          <p className="text-sm text-gray-500">High Risk</p>
        </div>
        <div className="card text-center">
          <p className="text-2xl font-bold">
            ${transactions.reduce((sum, t) => sum + t.amount, 0).toLocaleString()}
          </p>
          <p className="text-sm text-gray-500">Total Volume</p>
        </div>
      </div>

      {/* Transaction Table */}
      <TransactionTable
        transactions={transactions}
        loading={loading}
        onRefresh={fetchTransactions}
        onViewDetails={handleViewDetails}
      />

      {/* Transaction Details Modal */}
      <TransactionDetails
        transaction={selectedTransaction}
        isOpen={showDetails}
        onClose={() => setShowDetails(false)}
      />
    </div>
  );
};

export default Transactions;