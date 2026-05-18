import React, { useState, useEffect } from 'react';
import FraudChart from '../components/Dashboard/FraudChart';
import FeatureImportance from '../components/Explainability/FeatureImportance';

const Analytics = () => {
  const [analytics, setAnalytics] = useState({
    riskDistribution: null,
    fraudByType: null,
    alertsTrend: null,
    performanceMetrics: null
  });
  const [loading, setLoading] = useState(true);
  const [dateRange, setDateRange] = useState('7d');

  useEffect(() => {
    // Set mock data
    setAnalytics({
      riskDistribution: {
        labels: ['Low Risk (<0.3)', 'Medium Risk (0.3-0.7)', 'High Risk (>0.7)'],
        datasets: [{
          data: [8500, 2800, 1150],
          backgroundColor: ['#10b981', '#f59e0b', '#ef4444'],
          borderWidth: 0
        }]
      },
      fraudByType: {
        labels: ['Online', 'Wire Transfer', 'ATM', 'In Store'],
        values: [68, 42, 23, 18]
      },
      alertsTrend: {
        labels: ['Week 1', 'Week 2', 'Week 3', 'Week 4'],
        datasets: [{
          label: 'Alerts',
          data: [42, 38, 45, 52],
          borderColor: '#ef4444',
          backgroundColor: 'rgba(239, 68, 68, 0.1)',
          fill: true
        }]
      },
      performanceMetrics: {
        accuracy: 0.96,
        precision: 0.94,
        recall: 0.91,
        f1_score: 0.925
      }
    });
    setLoading(false);
  }, []);

  const barChartData = analytics.fraudByType ? {
    labels: analytics.fraudByType.labels,
    datasets: [{
      label: 'Fraud Count',
      data: analytics.fraudByType.values,
      backgroundColor: '#ef4444',
      borderRadius: 8
    }]
  } : null;

  const performanceMetrics = analytics.performanceMetrics || {};

  if (loading) {
    return (
      <div className="flex justify-center items-center h-96">
        <div className="spinner"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-2xl font-bold text-gray-800 dark:text-white">Analytics</h1>
          <p className="text-gray-500 dark:text-gray-400">Advanced fraud analytics and insights</p>
        </div>
        <div className="flex gap-2">
          <button
            onClick={() => setDateRange('7d')}
            className={`px-3 py-1 rounded ${dateRange === '7d' ? 'bg-blue-500 text-white' : 'bg-gray-100'}`}
          >
            7 Days
          </button>
          <button
            onClick={() => setDateRange('30d')}
            className={`px-3 py-1 rounded ${dateRange === '30d' ? 'bg-blue-500 text-white' : 'bg-gray-100'}`}
          >
            30 Days
          </button>
        </div>
      </div>

      {/* Performance Metrics */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="card text-center">
          <p className="text-2xl font-bold text-green-600">{(performanceMetrics.accuracy * 100).toFixed(1)}%</p>
          <p className="text-sm text-gray-500">Model Accuracy</p>
        </div>
        <div className="card text-center">
          <p className="text-2xl font-bold text-blue-600">{(performanceMetrics.precision * 100).toFixed(1)}%</p>
          <p className="text-sm text-gray-500">Precision</p>
        </div>
        <div className="card text-center">
          <p className="text-2xl font-bold text-yellow-600">{(performanceMetrics.recall * 100).toFixed(1)}%</p>
          <p className="text-sm text-gray-500">Recall</p>
        </div>
        <div className="card text-center">
          <p className="text-2xl font-bold text-purple-600">{(performanceMetrics.f1_score * 100).toFixed(1)}%</p>
          <p className="text-sm text-gray-500">F1 Score</p>
        </div>
      </div>

      {/* Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <FraudChart data={analytics.riskDistribution} type="pie" title="Risk Score Distribution" />
        <FraudChart data={barChartData} type="bar" title="Fraud by Transaction Type" />
      </div>

      {/* Alert Trend */}
      <FraudChart
        data={analytics.alertsTrend}
        type="line"
        title="Alert Trend Over Time"
      />

      {/* Feature Importance */}
      <FeatureImportance />
    </div>
  );
};

export default Analytics;