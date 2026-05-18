import React, { useState, useEffect } from 'react';

const AlertFilters = ({ alerts, onFilterChange }) => {
  const [filters, setFilters] = useState({
    severity: '',
    status: '',
    search: ''
  });

  useEffect(() => {
    applyFilters();
  }, [filters, alerts]);

  const applyFilters = () => {
    let filtered = [...alerts];

    if (filters.severity) {
      filtered = filtered.filter(a => a.severity === filters.severity);
    }

    if (filters.status) {
      filtered = filtered.filter(a => a.status === filters.status);
    }

    if (filters.search) {
      const searchLower = filters.search.toLowerCase();
      filtered = filtered.filter(a => 
        a.message?.toLowerCase().includes(searchLower) ||
        a.transaction_id?.toLowerCase().includes(searchLower)
      );
    }

    onFilterChange(filtered);
  };

  const handleChange = (field, value) => {
    setFilters({ ...filters, [field]: value });
  };

  const handleReset = () => {
    setFilters({
      severity: '',
      status: '',
      search: ''
    });
  };

  const getStats = () => {
    const total = alerts.length;
    const high = alerts.filter(a => a.severity === 'high').length;
    const medium = alerts.filter(a => a.severity === 'medium').length;
    const low = alerts.filter(a => a.severity === 'low').length;
    const pending = alerts.filter(a => a.status === 'pending').length;

    return { total, high, medium, low, pending };
  };

  const stats = getStats();

  return (
    <div className="card">
      {/* Stats Summary */}
      <div className="grid grid-cols-2 md:grid-cols-5 gap-3 mb-4 pb-4 border-b">
        <div className="text-center">
          <p className="text-2xl font-bold">{stats.total}</p>
          <p className="text-xs text-gray-500">Total Alerts</p>
        </div>
        <div className="text-center">
          <p className="text-2xl font-bold text-red-600">{stats.high}</p>
          <p className="text-xs text-gray-500">High Severity</p>
        </div>
        <div className="text-center">
          <p className="text-2xl font-bold text-yellow-600">{stats.medium}</p>
          <p className="text-xs text-gray-500">Medium Severity</p>
        </div>
        <div className="text-center">
          <p className="text-2xl font-bold text-blue-600">{stats.low}</p>
          <p className="text-xs text-gray-500">Low Severity</p>
        </div>
        <div className="text-center">
          <p className="text-2xl font-bold text-orange-600">{stats.pending}</p>
          <p className="text-xs text-gray-500">Pending</p>
        </div>
      </div>

      {/* Filter Controls */}
      <div className="flex flex-col md:flex-row gap-3">
        <div className="flex-1">
          <div className="relative">
            <i className="fas fa-search absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400"></i>
            <input
              type="text"
              placeholder="Search alerts..."
              value={filters.search}
              onChange={(e) => handleChange('search', e.target.value)}
              className="w-full pl-10 pr-3 py-2 border rounded-lg"
            />
          </div>
        </div>
        <select
          value={filters.severity}
          onChange={(e) => handleChange('severity', e.target.value)}
          className="px-3 py-2 border rounded-lg"
        >
          <option value="">All Severity</option>
          <option value="high">High</option>
          <option value="medium">Medium</option>
          <option value="low">Low</option>
        </select>
        <select
          value={filters.status}
          onChange={(e) => handleChange('status', e.target.value)}
          className="px-3 py-2 border rounded-lg"
        >
          <option value="">All Status</option>
          <option value="pending">Pending</option>
          <option value="acknowledged">Acknowledged</option>
          <option value="resolved">Resolved</option>
        </select>
        <button
          onClick={handleReset}
          className="px-4 py-2 text-gray-600 border rounded-lg hover:bg-gray-50"
        >
          <i className="fas fa-undo-alt mr-1"></i> Reset
        </button>
      </div>
    </div>
  );
};

export default AlertFilters;