import React, { useState, useEffect } from 'react';

const RealTimeMonitor = () => {
  const [transactions, setTransactions] = useState([]);
  const [stats, setStats] = useState({
    transactionsPerMinute: 0,
    avgRiskScore: 0,
    highRiskCount: 0
  });

  useEffect(() => {
    // Initial mock data
    const initialTx = [
      { id: 'TXN_001', amount: 1250.00, riskScore: 0.85, timestamp: new Date().toLocaleTimeString(), isFraud: true },
      { id: 'TXN_002', amount: 45.99, riskScore: 0.12, timestamp: new Date().toLocaleTimeString(), isFraud: false },
      { id: 'TXN_003', amount: 3200.00, riskScore: 0.92, timestamp: new Date().toLocaleTimeString(), isFraud: true },
    ];
    setTransactions(initialTx);
    
    // Simulate real-time data
    const interval = setInterval(() => {
      const newTransaction = {
        id: `TXN_${Math.random().toString(36).substr(2, 6).toUpperCase()}`,
        amount: Math.random() * 10000,
        riskScore: Math.random(),
        timestamp: new Date().toLocaleTimeString(),
        isFraud: Math.random() > 0.9
      };

      setTransactions(prev => [newTransaction, ...prev].slice(0, 10));
      
      // Update stats
      setStats(prev => {
        const newAvg = (prev.avgRiskScore + newTransaction.riskScore) / 2;
        return {
          transactionsPerMinute: Math.min(prev.transactionsPerMinute + 1, 60),
          avgRiskScore: Math.min(newAvg, 1),
          highRiskCount: prev.highRiskCount + (newTransaction.riskScore > 0.7 ? 1 : 0)
        };
      });
    }, 5000);

    return () => clearInterval(interval);
  }, []);

  const getRiskBadge = (score) => {
    if (score > 0.7) return <span className="px-2 py-1 text-xs rounded-full bg-red-100 text-red-700">High Risk</span>;
    if (score > 0.4) return <span className="px-2 py-1 text-xs rounded-full bg-yellow-100 text-yellow-700">Medium Risk</span>;
    return <span className="px-2 py-1 text-xs rounded-full bg-green-100 text-green-700">Low Risk</span>;
  };

  return (
    <div className="card">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold">Real-Time Monitor</h3>
        <div className="flex items-center gap-2">
          <span className="relative flex h-3 w-3">
            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-red-400 opacity-75"></span>
            <span className="relative inline-flex rounded-full h-3 w-3 bg-red-500"></span>
          </span>
          <span className="text-sm text-gray-500">Live</span>
        </div>
      </div>

      {/* Stats Summary */}
      <div className="grid grid-cols-3 gap-4 mb-4">
        <div className="text-center">
          <p className="text-2xl font-bold text-blue-600">{stats.transactionsPerMinute}</p>
          <p className="text-xs text-gray-500">Tx/min</p>
        </div>
        <div className="text-center">
          <p className="text-2xl font-bold text-yellow-600">{(stats.avgRiskScore * 100).toFixed(1)}%</p>
          <p className="text-xs text-gray-500">Avg Risk</p>
        </div>
        <div className="text-center">
          <p className="text-2xl font-bold text-red-600">{stats.highRiskCount}</p>
          <p className="text-xs text-gray-500">High Risk</p>
        </div>
      </div>

      {/* Transaction Feed */}
      <div className="space-y-2 max-h-96 overflow-y-auto">
        {transactions.map((tx) => (
          <div
            key={tx.id}
            className={`p-3 rounded-lg border transition-all ${
              tx.isFraud ? 'border-red-200 bg-red-50 dark:bg-red-900/20' : 'border-gray-200 dark:border-gray-700'
            }`}
          >
            <div className="flex items-center justify-between">
              <div>
                <p className="font-mono text-sm">{tx.id}</p>
                <p className="text-xs text-gray-500">{tx.timestamp}</p>
              </div>
              <div className="text-right">
                <p className="font-semibold">${tx.amount.toFixed(2)}</p>
                {getRiskBadge(tx.riskScore)}
              </div>
            </div>
            <div className="mt-2">
              <div className="w-full bg-gray-200 rounded-full h-1.5">
                <div
                  className="bg-blue-600 h-1.5 rounded-full transition-all duration-500"
                  style={{ width: `${tx.riskScore * 100}%` }}
                ></div>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default RealTimeMonitor;