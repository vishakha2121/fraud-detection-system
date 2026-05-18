import React, { useState } from 'react';

const TransactionFilters = ({ onFilter, onReset }) => {
  const [filters, setFilters] = useState({
    startDate: '',
    endDate: '',
    minAmount: '',
    maxAmount: '',
    riskLevel: '',
    transactionType: ''
  });

  const handleChange = (field, value) => {
    setFilters({ ...filters, [field]: value });
  };

  const handleApply = () => {
    if (onFilter) onFilter(filters);
  };

  const handleReset = () => {
    setFilters({
      startDate: '',
      endDate: '',
      minAmount: '',
      maxAmount: '',
      riskLevel: '',
      transactionType: ''
    });
    if (onReset) onReset();
  };

  return (
    <div className="mb-4 p-4 bg-gray-50 dark:bg-gray-800 rounded-lg">
      <div className="flex items-center justify-between mb-3">
        <h4 className="text-sm font-semibold">Filters</h4>
        <button onClick={handleReset} className="text-xs text-gray-500 hover:text-red-500">
          <i className="fas fa-undo-alt mr-1"></i> Reset
        </button>
      </div>
      
      <div className="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-6 gap-3">
        {/* Date Range */}
        <div>
          <label className="text-xs text-gray-500">From Date</label>
          <input
            type="date"
            value={filters.startDate}
            onChange={(e) => handleChange('startDate', e.target.value)}
            className="w-full px-2 py-1 text-sm border rounded"
          />
        </div>
        <div>
          <label className="text-xs text-gray-500">To Date</label>
          <input
            type="date"
            value={filters.endDate}
            onChange={(e) => handleChange('endDate', e.target.value)}
            className="w-full px-2 py-1 text-sm border rounded"
          />
        </div>

        {/* Amount Range */}
        <div>
          <label className="text-xs text-gray-500">Min Amount</label>
          <input
            type="number"
            placeholder="$0"
            value={filters.minAmount}
            onChange={(e) => handleChange('minAmount', e.target.value)}
            className="w-full px-2 py-1 text-sm border rounded"
          />
        </div>
        <div>
          <label className="text-xs text-gray-500">Max Amount</label>
          <input
            type="number"
            placeholder="$∞"
            value={filters.maxAmount}
            onChange={(e) => handleChange('maxAmount', e.target.value)}
            className="w-full px-2 py-1 text-sm border rounded"
          />
        </div>

        {/* Risk Level */}
        <div>
          <label className="text-xs text-gray-500">Risk Level</label>
          <select
            value={filters.riskLevel}
            onChange={(e) => handleChange('riskLevel', e.target.value)}
            className="w-full px-2 py-1 text-sm border rounded"
          >
            <option value="">All</option>
            <option value="high">High Risk</option>
            <option value="medium">Medium Risk</option>
            <option value="low">Low Risk</option>
          </select>
        </div>

        {/* Transaction Type */}
        <div>
          <label className="text-xs text-gray-500">Transaction Type</label>
          <select
            value={filters.transactionType}
            onChange={(e) => handleChange('transactionType', e.target.value)}
            className="w-full px-2 py-1 text-sm border rounded"
          >
            <option value="">All</option>
            <option value="online">Online</option>
            <option value="in_store">In Store</option>
            <option value="atm">ATM</option>
            <option value="wire_transfer">Wire Transfer</option>
          </select>
        </div>
      </div>

      <div className="mt-3 flex justify-end">
        <button
          onClick={handleApply}
          className="px-4 py-1 bg-blue-500 text-white rounded-lg text-sm hover:bg-blue-600"
        >
          <i className="fas fa-search mr-1"></i> Apply Filters
        </button>
      </div>
    </div>
  );
};

export default TransactionFilters;