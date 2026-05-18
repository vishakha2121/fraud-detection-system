import React, { useState, useEffect } from 'react';
import AlertCard from './AlertCard';
import AlertFilters from './AlertFilters';

const AlertList = () => {
  const [alerts, setAlerts] = useState([]);
  const [filteredAlerts, setFilteredAlerts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedAlert, setSelectedAlert] = useState(null);

  useEffect(() => {
    fetchAlerts();
    
    // WebSocket for real-time alerts
    const ws = new WebSocket('ws://localhost:8000/ws/alerts');
    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      if (data.type === 'alert') {
        setAlerts(prev => [data.data, ...prev]);
        setFilteredAlerts(prev => [data.data, ...prev]);
      }
    };

    return () => ws.close();
  }, []);

  const fetchAlerts = async () => {
    try {
      const response = await fetch('/api/alerts/?limit=50');
      const data = await response.json();
      setAlerts(data);
      setFilteredAlerts(data);
    } catch (error) {
      console.error('Error fetching alerts:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleResolve = async (alertId) => {
    try {
      await fetch(`/api/alerts/${alertId}/resolve`, { method: 'POST' });
      setAlerts(prev => prev.map(a => 
        a.id === alertId ? { ...a, status: 'resolved' } : a
      ));
    } catch (error) {
      console.error('Error resolving alert:', error);
    }
  };

  const handleAcknowledge = async (alertId) => {
    try {
      await fetch(`/api/alerts/${alertId}/acknowledge`, { method: 'POST' });
      setAlerts(prev => prev.map(a => 
        a.id === alertId ? { ...a, status: 'acknowledged' } : a
      ));
    } catch (error) {
      console.error('Error acknowledging alert:', error);
    }
  };

  if (loading) {
    return (
      <div className="card">
        <div className="animate-pulse space-y-4">
          {[...Array(3)].map((_, i) => (
            <div key={i} className="h-32 bg-gray-200 rounded"></div>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <div className="flex justify-between items-center">
        <h2 className="text-2xl font-bold">Fraud Alerts</h2>
        <div className="flex gap-2">
          <button
            onClick={fetchAlerts}
            className="px-3 py-1 text-sm bg-gray-100 rounded-lg hover:bg-gray-200"
          >
            <i className="fas fa-sync-alt mr-1"></i> Refresh
          </button>
        </div>
      </div>

      <AlertFilters alerts={alerts} onFilterChange={setFilteredAlerts} />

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
              onClick={setSelectedAlert}
            />
          ))
        )}
      </div>
    </div>
  );
};

export default AlertList;