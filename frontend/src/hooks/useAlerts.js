import { useState, useEffect, useCallback } from 'react';

export const useAlerts = () => {
  const [alerts, setAlerts] = useState([]);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [newAlert, setNewAlert] = useState(null);

  useEffect(() => {
    fetchAlerts();
    fetchStats();
  }, []);

  const fetchAlerts = useCallback(async (filters = {}) => {
    setLoading(true);
    try {
      // Mock data
      const mockAlerts = [
        {
          id: 1,
          alert_id: "ALT_001",
          transaction_id: "TXN_12345",
          risk_score: 0.89,
          severity: "high",
          message: "Suspicious transaction detected",
          status: "pending",
          created_at: new Date().toISOString()
        }
      ];
      setAlerts(mockAlerts);
    } catch (error) {
      console.error('Error fetching alerts:', error);
    } finally {
      setLoading(false);
    }
  }, []);

  const fetchStats = useCallback(async () => {
    try {
      const mockStats = {
        total_alerts: 156,
        pending_alerts: 28,
        resolved_alerts: 118,
        high_severity: 52,
        resolution_rate: 0.756
      };
      setStats(mockStats);
    } catch (error) {
      console.error('Error fetching stats:', error);
    }
  }, []);

  const resolveAlert = useCallback(async (alertId, resolutionNote = '') => {
    try {
      setAlerts(prev => prev.map(a => 
        a.id === alertId ? { ...a, status: 'resolved' } : a
      ));
      await fetchStats();
      return true;
    } catch (error) {
      console.error('Error resolving alert:', error);
      return false;
    }
  }, [fetchStats]);

  const acknowledgeAlert = useCallback(async (alertId) => {
    try {
      setAlerts(prev => prev.map(a => 
        a.id === alertId ? { ...a, status: 'acknowledged' } : a
      ));
      await fetchStats();
      return true;
    } catch (error) {
      console.error('Error acknowledging alert:', error);
      return false;
    }
  }, [fetchStats]);

  return {
    alerts,
    stats,
    loading,
    newAlert,
    fetchAlerts,
    fetchStats,
    resolveAlert,
    acknowledgeAlert
  };
};

export default useAlerts;