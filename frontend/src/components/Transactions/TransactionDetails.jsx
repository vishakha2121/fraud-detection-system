import React, { useState, useEffect } from 'react';
import Modal from '../Common/Modal';

const TransactionDetails = ({ transaction, isOpen, onClose }) => {
  const [explanation, setExplanation] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (transaction && isOpen) {
      fetchExplanation();
    }
  }, [transaction, isOpen]);

  const fetchExplanation = async () => {
    setLoading(true);
    try {
      const response = await fetch(`/api/explain/${transaction.transaction_id}`);
      const data = await response.json();
      setExplanation(data.data);
    } catch (error) {
      console.error('Error fetching explanation:', error);
    } finally {
      setLoading(false);
    }
  };

  const formatAmount = (amount) => {
    return new Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD'
    }).format(amount);
  };

  const formatDate = (date) => {
    return new Date(date).toLocaleString();
  };

  if (!transaction) return null;

  return (
    <Modal isOpen={isOpen} onClose={onClose} title="Transaction Details" size="large">
      <div className="space-y-4">
        {/* Header Info */}
        <div className="grid grid-cols-2 gap-4 p-4 bg-gray-50 dark:bg-gray-800 rounded-lg">
          <div>
            <p className="text-sm text-gray-500">Transaction ID</p>
            <p className="font-mono text-sm">{transaction.transaction_id}</p>
          </div>
          <div>
            <p className="text-sm text-gray-500">Timestamp</p>
            <p className="text-sm">{formatDate(transaction.timestamp)}</p>
          </div>
          <div>
            <p className="text-sm text-gray-500">Amount</p>
            <p className="text-xl font-bold">{formatAmount(transaction.amount)}</p>
          </div>
          <div>
            <p className="text-sm text-gray-500">Risk Score</p>
            <div className="flex items-center gap-2">
              <div className="flex-1 bg-gray-200 rounded-full h-2">
                <div
                  className="bg-blue-600 h-2 rounded-full"
                  style={{ width: `${transaction.risk_score * 100}%` }}
                ></div>
              </div>
              <span className="text-sm font-semibold">{(transaction.risk_score * 100).toFixed(0)}%</span>
            </div>
          </div>
        </div>

        {/* Transaction Details */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="space-y-2">
            <h4 className="font-semibold">Transaction Information</h4>
            <div className="space-y-1 text-sm">
              <p><span className="text-gray-500">Type:</span> {transaction.transaction_type}</p>
              <p><span className="text-gray-500">Location:</span> {transaction.location || 'N/A'}</p>
              <p><span className="text-gray-500">User ID:</span> {transaction.user_id || 'N/A'}</p>
              <p><span className="text-gray-500">Device ID:</span> {transaction.device_id || 'N/A'}</p>
              <p><span className="text-gray-500">IP Address:</span> {transaction.ip_address || 'N/A'}</p>
            </div>
          </div>

          <div className="space-y-2">
            <h4 className="font-semibold">Risk Analysis</h4>
            <div className="space-y-1 text-sm">
              <p><span className="text-gray-500">Fraud Probability:</span> {(transaction.fraud_probability * 100).toFixed(1)}%</p>
              <p><span className="text-gray-500">Risk Level:</span> 
                <span className={`ml-2 px-2 py-0.5 rounded-full text-xs ${
                  transaction.risk_level === 'high' ? 'bg-red-100 text-red-700' :
                  transaction.risk_level === 'medium' ? 'bg-yellow-100 text-yellow-700' :
                  'bg-green-100 text-green-700'
                }`}>
                  {transaction.risk_level?.toUpperCase()}
                </span>
              </p>
              <p><span className="text-gray-500">Model Used:</span> {transaction.model_used || 'Ensemble'}</p>
            </div>
          </div>
        </div>

        {/* SHAP Explanation */}
        {loading ? (
          <div className="text-center py-8">
            <div className="spinner mx-auto"></div>
            <p className="text-sm text-gray-500 mt-2">Loading explanation...</p>
          </div>
        ) : explanation && (
          <div className="space-y-2">
            <h4 className="font-semibold">AI Explanation (SHAP Values)</h4>
            <div className="bg-gray-50 dark:bg-gray-800 rounded-lg p-4">
              <p className="text-sm mb-3">{explanation.summary}</p>
              <div className="space-y-2">
                <p className="text-xs text-gray-500">Top Contributing Factors:</p>
                {explanation.top_contributors?.map((contributor, idx) => (
                  <div key={idx} className="flex items-center justify-between text-sm">
                    <span>{contributor.feature}</span>
                    <span className={contributor.shap_value > 0 ? 'text-red-600' : 'text-green-600'}>
                      {contributor.shap_value > 0 ? '+' : ''}{contributor.shap_value.toFixed(3)}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* Actions */}
        <div className="flex justify-end gap-3 pt-4 border-t">
          <button
            onClick={onClose}
            className="px-4 py-2 border rounded-lg hover:bg-gray-50"
          >
            Close
          </button>
          <button
            className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600"
          >
            <i className="fas fa-flag mr-1"></i> Report Issue
          </button>
        </div>
      </div>
    </Modal>
  );
};

export default TransactionDetails;