import React, { useState, useEffect } from 'react';
import AlertCard from '../components/Alerts/AlertCard';
import AlertFilters from '../components/Alerts/AlertFilters';

const Alerts = () => {
  const [alerts, setAlerts] = useState([]);
  const [filteredAlerts, setFilteredAlerts] = useState([]);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchAlerts();
    fetchStats();
  }, []);

  const fetchAlerts = async () => {
    setLoading(true);
    try {
      // Mock data for alerts
      const mockAlerts = [
        {
          id: 1,
          alert_id: "ALT_001",
          transaction_id: "TXN_12345",
          risk_score: 0.89,
          severity: "high",
          message: "Suspicious wire transfer detected from high-risk location",
          status: "pending",
          priority: 5,
          created_at: new Date().toISOString(),
          title: "High Risk Transaction Alert"
        },
        {
          id: 2,
          alert_id: "ALT_002",
          transaction_id: "TXN_12346",
          risk_score: 0.72,
          severity: "high",
          message: "Multiple failed attempts followed by successful transaction",
          status: "pending",
          priority: 4,
          created_at: new Date(Date.now() - 3600000).toISOString(),
          title: "Suspicious Activity Pattern"
        },
        {
          id: 3,
          alert_id: "ALT_003",
          transaction_id: "TXN_12347",
          risk_score: 0.65,
          severity: "medium",
          message: "Unusual transaction amount from new device",
          status: "acknowledged",
          priority: 3,
          created_at: new Date(Date.now() - 7200000).toISOString(),
          title: "Device Change Alert"
        },
        {
          id: 4,
          alert_id: "ALT_004",
          transaction_id: "TXN_12348",
          risk_score: 0.45,
          severity: "medium",
          message: "Transaction from unusual location",
          status: "pending",
          priority: 2,
          created_at: new Date(Date.now() - 86400000).toISOString(),
          title: "Location Anomaly"
        },
        {
          id: 5,
          alert_id: "ALT_005",
          transaction_id: "TXN_12349",
          risk_score: 0.28,
          severity: "low",
          message: "Slightly higher than average transaction amount",
          status: "resolved",
          priority: 1,
          created_at: new Date(Date.now() - 172800000).toISOString(),
          title: "Amount Alert"
        }
      ];
      setAlerts(mockAlerts);
      setFilteredAlerts(mockAlerts);
    } catch (error) {
      console.error('Error fetching alerts:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchStats = async () => {
    try {
      // Mock stats data
      const mockStats = {
        total_alerts: 156,
        pending_alerts: 28,
        resolved_alerts: 118,
        acknowledged_alerts: 10,
        high_severity_alerts: 52,
        medium_severity_alerts: 68,
        low_severity_alerts: 36,
        resolution_rate: 0.756
      };
      setStats(mockStats);
    } catch (error) {
      console.error('Error fetching stats:', error);
    }
  };

  const handleResolve = async (alertId) => {
    try {
      setAlerts(prev => prev.map(a => 
        a.id === alertId ? { ...a, status: 'resolved' } : a
      ));
      await fetchStats();
    } catch (error) {
      console.error('Error resolving alert:', error);
    }
  };

  const handleAcknowledge = async (alertId) => {
    try {
      setAlerts(prev => prev.map(a => 
        a.id === alertId ? { ...a, status: 'acknowledged' } : a
      ));
      await fetchStats();
    } catch (error) {
      console.error('Error acknowledging alert:', error);
    }
  };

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
          <h1 className="text-2xl font-bold text-gray-800 dark:text-white">Fraud Alerts</h1>
          <p className="text-gray-500 dark:text-gray-400">Monitor and manage fraud alerts</p>
        </div>
        <div className="flex gap-3">
          <button
            onClick={fetchAlerts}
            className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors"
          >
            <i className="fas fa-sync-alt mr-2"></i>
            Refresh
          </button>
        </div>
      </div>

      {/* Stats Cards */}
      {stats && (
        <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
          <div className="card text-center">
            <p className="text-2xl font-bold">{stats.total_alerts}</p>
            <p className="text-sm text-gray-500">Total Alerts</p>
          </div>
          <div className="card text-center">
            <p className="text-2xl font-bold text-red-600">{stats.high_severity_alerts}</p>
            <p className="text-sm text-gray-500">High Severity</p>
          </div>
          <div className="card text-center">
            <p className="text-2xl font-bold text-yellow-600">{stats.medium_severity_alerts}</p>
            <p className="text-sm text-gray-500">Medium Severity</p>
          </div>
          <div className="card text-center">
            <p className="text-2xl font-bold text-orange-600">{stats.pending_alerts}</p>
            <p className="text-sm text-gray-500">Pending</p>
          </div>
          <div className="card text-center">
            <p className="text-2xl font-bold text-green-600">{(stats.resolution_rate * 100).toFixed(0)}%</p>
            <p className="text-sm text-gray-500">Resolution Rate</p>
          </div>
        </div>
      )}

      {/* Alert Filters */}
      <AlertFilters alerts={alerts} onFilterChange={setFilteredAlerts} />

      {/* Alert List */}
      <div className="space-y-3">
        {filteredAlerts.length === 0 ? (
          <div className="card text-center py-12">
            <i className="fas fa-check-circle text-5xl text-green-500 mb-3"></i>
            <p className="text-gray-500">No alerts found</p>
          </div>
        ) : (
          filteredAlerts.map((alert) => (
            <AlertCard
              key={alert.id}
              alert={alert}
              onResolve={handleResolve}
              onAcknowledge={handleAcknowledge}
            />
          ))
        )}
      </div>
    </div>
  );
};

export default Alerts;