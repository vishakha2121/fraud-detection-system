import React, { useState, useEffect } from 'react';
import StatsCard from '../components/Dashboard/StatsCard';
import FraudChart from '../components/Dashboard/FraudChart';
import RealTimeMonitor from '../components/Dashboard/RealTimeMonitor';
import RiskGauge from '../components/Dashboard/RiskGauge';

const Dashboard = () => {
  const [stats, setStats] = useState({
    totalTransactions: 12450,
    totalAlerts: 156,
    fraudRate: 0.045,
    avgRiskScore: 0.23,
    pendingAlerts: 28,
    highRiskCount: 52
  });
  const [chartData, setChartData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Set mock data for demonstration
    setChartData({
      labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
      datasets: [
        {
          label: 'Transactions',
          data: [1200, 1350, 1400, 1250, 1550, 1800, 2100],
          borderColor: '#3b82f6',
          backgroundColor: 'rgba(59, 130, 246, 0.1)',
          fill: true,
          tension: 0.4
        },
        {
          label: 'Fraudulent',
          data: [45, 52, 48, 55, 62, 78, 95],
          borderColor: '#ef4444',
          backgroundColor: 'rgba(239, 68, 68, 0.1)',
          fill: true,
          tension: 0.4
        }
      ]
    });
    setLoading(false);
  }, []);

  const statsCards = [
    { title: 'Total Transactions', value: stats.totalTransactions?.toLocaleString() || '0', icon: 'fas fa-exchange-alt', color: 'blue', change: 12 },
    { title: 'Fraud Alerts', value: stats.totalAlerts?.toLocaleString() || '0', icon: 'fas fa-bell', color: 'red', change: 8 },
    { title: 'Fraud Rate', value: `${(stats.fraudRate * 100).toFixed(1)}%`, icon: 'fas fa-chart-line', color: 'yellow', change: -3 },
    { title: 'Avg Risk Score', value: `${(stats.avgRiskScore * 100).toFixed(0)}%`, icon: 'fas fa-chart-pie', color: 'purple', change: 5 },
    { title: 'Pending Alerts', value: stats.pendingAlerts?.toLocaleString() || '0', icon: 'fas fa-clock', color: 'orange', change: -2 },
    { title: 'High Risk', value: stats.highRiskCount?.toLocaleString() || '0', icon: 'fas fa-exclamation-triangle', color: 'red', change: 15 }
  ];

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-800 dark:text-white">Dashboard</h1>
        <p className="text-gray-500 dark:text-gray-400">Real-time fraud detection overview</p>
      </div>

      {/* Stats Cards Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4">
        {statsCards.map((stat, idx) => (
          <StatsCard
            key={idx}
            title={stat.title}
            value={stat.value}
            icon={stat.icon}
            color={stat.color}
            change={stat.change}
            isLoading={loading}
          />
        ))}
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2">
          <FraudChart
            data={chartData}
            type="line"
            title="Transaction Trends (Last 7 Days)"
          />
        </div>
        <div>
          <RiskGauge score={stats.avgRiskScore || 0.25} title="Global Risk Score" />
        </div>
      </div>

      {/* Real-time Monitor */}
      <div className="grid grid-cols-1 gap-6">
        <RealTimeMonitor />
      </div>
    </div>
  );
};

export default Dashboard;