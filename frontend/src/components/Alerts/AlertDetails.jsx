import React from 'react';
import Modal from '../Common/Modal';

const AlertDetails = ({ alert, isOpen, onClose, onResolve }) => {
  const getSeverityColor = () => {
    switch (alert?.severity) {
      case 'high': return 'text-red-600 bg-red-50';
      case 'medium': return 'text-yellow-600 bg-yellow-50';
      case 'low': return 'text-blue-600 bg-blue-50';
      default: return 'text-gray-600 bg-gray-50';
    }
  };

  const formatDate = (date) => {
    if (!date) return 'N/A';
    return new Date(date).toLocaleString();
  };

  if (!alert) return null;

  return (
    <Modal isOpen={isOpen} onClose={onClose} title="Alert Details" size="large">
      <div className="space-y-4">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div className={`px-3 py-1 rounded-full text-sm font-medium ${getSeverityColor()}`}>
            {alert.severity?.toUpperCase()} SEVERITY
          </div>
          <div className={`px-3 py-1 rounded-full text-sm ${
            alert.status === 'resolved' ? 'bg-green-100 text-green-700' :
            alert.status === 'acknowledged' ? 'bg-blue-100 text-blue-700' :
            'bg-red-100 text-red-700'
          }`}>
            {alert.status?.toUpperCase()}
          </div>
        </div>

        {/* Message */}
        <div>
          <h3 className="text-lg font-semibold mb-2">{alert.title || 'Fraud Alert'}</h3>
          <p className="text-gray-600">{alert.message}</p>
        </div>

        {/* Details Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 p-4 bg-gray-50 rounded-lg">
          <div>
            <p className="text-sm text-gray-500">Alert ID</p>
            <p className="font-mono text-sm">{alert.alert_id}</p>
          </div>
          <div>
            <p className="text-sm text-gray-500">Transaction ID</p>
            <p className="font-mono text-sm">{alert.transaction_id}</p>
          </div>
          <div>
            <p className="text-sm text-gray-500">Risk Score</p>
            <div className="flex items-center gap-2">
              <div className="flex-1 bg-gray-200 rounded-full h-2">
                <div
                  className="bg-blue-600 h-2 rounded-full"
                  style={{ width: `${alert.risk_score * 100}%` }}
                ></div>
              </div>
              <span className="text-sm font-semibold">{(alert.risk_score * 100).toFixed(0)}%</span>
            </div>
          </div>
          <div>
            <p className="text-sm text-gray-500">Created At</p>
            <p className="text-sm">{formatDate(alert.created_at)}</p>
          </div>
          {alert.resolved_at && (
            <div>
              <p className="text-sm text-gray-500">Resolved At</p>
              <p className="text-sm">{formatDate(alert.resolved_at)}</p>
            </div>
          )}
          {alert.resolved_by && (
            <div>
              <p className="text-sm text-gray-500">Resolved By</p>
              <p className="text-sm">{alert.resolved_by}</p>
            </div>
          )}
        </div>

        {/* Explanation */}
        {alert.explanation && (
          <div>
            <h4 className="font-semibold mb-2">Explanation</h4>
            <div className="bg-gray-50 rounded-lg p-4">
              <p className="text-sm">{alert.explanation.summary || JSON.stringify(alert.explanation)}</p>
            </div>
          </div>
        )}

        {/* Triggering Factors */}
        {alert.triggering_factors && alert.triggering_factors.length > 0 && (
          <div>
            <h4 className="font-semibold mb-2">Triggering Factors</h4>
            <div className="flex flex-wrap gap-2">
              {alert.triggering_factors.map((factor, idx) => (
                <span key={idx} className="px-2 py-1 bg-red-100 text-red-700 rounded-full text-xs">
                  {factor}
                </span>
              ))}
            </div>
          </div>
        )}

        {/* Resolution Note */}
        {alert.resolution_note && (
          <div>
            <h4 className="font-semibold mb-2">Resolution Note</h4>
            <p className="text-sm text-gray-600">{alert.resolution_note}</p>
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
          {alert.status !== 'resolved' && (
            <button
              onClick={() => onResolve(alert.id)}
              className="px-4 py-2 bg-green-500 text-white rounded-lg hover:bg-green-600"
            >
              <i className="fas fa-check mr-1"></i> Resolve Alert
            </button>
          )}
        </div>
      </div>
    </Modal>
  );
};

export default AlertDetails;