import React, { useState } from 'react';

const TransactionRow = ({ transaction, onViewDetails }) => {
  const [expanded, setExpanded] = useState(false);

  const getRiskBadge = (score) => {
    if (score > 0.7) return <span className="badge-danger">High Risk</span>;
    if (score > 0.4) return <span className="badge-warning">Medium Risk</span>;
    return <span className="badge-success">Low Risk</span>;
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

  return (
    <>
      <tr className="border-b border-gray-100 hover:bg-gray-50 dark:hover:bg-gray-800 transition-colors">
        <td className="py-3 px-4 font-mono text-sm">{transaction.transaction_id?.slice(0, 12)}...</td>
        <td className="py-3 px-4 font-semibold">{formatAmount(transaction.amount)}</td>
        <td className="py-3 px-4">
          <span className="px-2 py-1 bg-gray-100 dark:bg-gray-700 rounded text-xs">
            {transaction.transaction_type}
          </span>
        </td>
        <td className="py-3 px-4">
          <div className="flex items-center gap-2">
            <div className="w-16 bg-gray-200 rounded-full h-1.5">
              <div
                className="bg-blue-600 h-1.5 rounded-full"
                style={{ width: `${transaction.risk_score * 100}%` }}
              ></div>
            </div>
            <span className="text-sm">{(transaction.risk_score * 100).toFixed(0)}%</span>
          </div>
        </td>
        <td className="py-3 px-4 text-sm">{formatDate(transaction.timestamp)}</td>
        <td className="py-3 px-4">{getRiskBadge(transaction.risk_score)}</td>
        <td className="py-3 px-4">
          <button
            onClick={() => setExpanded(!expanded)}
            className="text-blue-500 hover:text-blue-600"
          >
            <i className={`fas fa-chevron-${expanded ? 'up' : 'down'}`}></i>
          </button>
        </td>
      </tr>
      {expanded && (
        <tr className="bg-gray-50 dark:bg-gray-800">
          <td colSpan="7" className="py-4 px-4">
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
              <div>
                <p className="text-gray-500">User ID</p>
                <p className="font-mono">{transaction.user_id || 'N/A'}</p>
              </div>
              <div>
                <p className="text-gray-500">Location</p>
                <p>{transaction.location || 'N/A'}</p>
              </div>
              <div>
                <p className="text-gray-500">Device ID</p>
                <p className="font-mono">{transaction.device_id?.slice(0, 15) || 'N/A'}</p>
              </div>
              <div>
                <p className="text-gray-500">IP Address</p>
                <p>{transaction.ip_address || 'N/A'}</p>
              </div>
            </div>
            {transaction.explanation && (
              <div className="mt-3 pt-3 border-t border-gray-200">
                <p className="text-gray-500 mb-1">Explanation</p>
                <p className="text-sm">{transaction.explanation.summary || 'No explanation available'}</p>
              </div>
            )}
          </td>
        </tr>
      )}
    </>
  );
};

export default TransactionRow;