import React from 'react';

const AlertCard = ({ alert, onResolve, onAcknowledge }) => {
  const getSeverityIcon = () => {
    switch (alert.severity) {
      case 'high': return 'fas fa-skull-crosswalk text-red-500';
      case 'medium': return 'fas fa-exclamation-triangle text-yellow-500';
      case 'low': return 'fas fa-info-circle text-blue-500';
      default: return 'fas fa-bell';
    }
  };

  const getStatusBadge = () => {
    switch (alert.status) {
      case 'resolved': return <span className="px-2 py-1 text-xs rounded-full bg-green-100 text-green-700">Resolved</span>;
      case 'acknowledged': return <span className="px-2 py-1 text-xs rounded-full bg-blue-100 text-blue-700">Acknowledged</span>;
      default: return <span className="px-2 py-1 text-xs rounded-full bg-red-100 text-red-700">Pending</span>;
    }
  };

  const getTimeAgo = (date) => {
    const seconds = Math.floor((new Date() - new Date(date)) / 1000);
    if (seconds < 60) return `${seconds} seconds ago`;
    const minutes = Math.floor(seconds / 60);
    if (minutes < 60) return `${minutes} minutes ago`;
    const hours = Math.floor(minutes / 60);
    if (hours < 24) return `${hours} hours ago`;
    return `${Math.floor(hours / 24)} days ago`;
  };

  return (
    <div
      className={`card border-l-4 transition-all hover:shadow-lg ${
        alert.severity === 'high' ? 'border-l-red-500' :
        alert.severity === 'medium' ? 'border-l-yellow-500' :
        'border-l-blue-500'
      }`}
    >
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="flex items-start gap-3">
          <div className="mt-1">
            <i className={`${getSeverityIcon()} text-xl`}></i>
          </div>
          <div>
            <div className="flex items-center gap-2 mb-1">
              <h3 className="font-semibold">{alert.title || 'Fraud Alert'}</h3>
              {getStatusBadge()}
            </div>
            <p className="text-sm text-gray-600 dark:text-gray-400">{alert.message}</p>
            <div className="flex items-center gap-3 mt-2 text-xs text-gray-500">
              <span>
                <i className="far fa-clock mr-1"></i>
                {getTimeAgo(alert.created_at)}
              </span>
              <span>
                <i className="fas fa-chart-line mr-1"></i>
                Score: {(alert.risk_score * 100).toFixed(0)}%
              </span>
              {alert.transaction_id && (
                <span className="font-mono">
                  <i className="fas fa-exchange-alt mr-1"></i>
                  {alert.transaction_id.slice(0, 12)}...
                </span>
              )}
            </div>
          </div>
        </div>

        {/* Actions */}
        <div className="flex gap-2">
          {alert.status === 'pending' && (
            <>
              <button
                onClick={() => onAcknowledge(alert.id)}
                className="px-3 py-1 text-sm bg-blue-500 text-white rounded-lg hover:bg-blue-600"
              >
                Acknowledge
              </button>
              <button
                onClick={() => onResolve(alert.id)}
                className="px-3 py-1 text-sm border rounded-lg hover:bg-gray-50"
              >
                Resolve
              </button>
            </>
          )}
          {alert.status === 'acknowledged' && (
            <button
              onClick={() => onResolve(alert.id)}
              className="px-3 py-1 text-sm bg-green-500 text-white rounded-lg hover:bg-green-600"
            >
              Mark Resolved
            </button>
          )}
        </div>
      </div>
    </div>
  );
};

export default AlertCard;