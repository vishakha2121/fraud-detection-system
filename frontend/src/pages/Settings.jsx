import React, { useState, useEffect } from 'react';
import { api } from '../services/api';

const Settings = () => {
  const [settings, setSettings] = useState({
    fraudThreshold: 0.7,
    alertRetentionDays: 30,
    emailNotifications: true,
    webSocketEnabled: true,
    autoResolveAlerts: false,
    theme: 'light'
  });
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    loadSettings();
  }, []);

  const loadSettings = async () => {
    try {
      const response = await api.get('/model/threshold');
      if (response.data.success) {
        setSettings(prev => ({
          ...prev,
          fraudThreshold: response.data.data.threshold
        }));
      }
    } catch (error) {
      console.error('Error loading settings:', error);
    }
  };

  const saveSettings = async () => {
    setSaving(true);
    try {
      await api.put('/model/threshold', { threshold_value: settings.fraudThreshold });
      
      // Save other settings to localStorage
      localStorage.setItem('appSettings', JSON.stringify(settings));
      
      // Apply theme
      if (settings.theme === 'dark') {
        document.documentElement.setAttribute('data-theme', 'dark');
      } else {
        document.documentElement.setAttribute('data-theme', 'light');
      }
      
      alert('Settings saved successfully!');
    } catch (error) {
      console.error('Error saving settings:', error);
      alert('Error saving settings');
    } finally {
      setSaving(false);
    }
  };

  const handleChange = (key, value) => {
    setSettings(prev => ({ ...prev, [key]: value }));
  };

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-800 dark:text-white">Settings</h1>
        <p className="text-gray-500 dark:text-gray-400">Configure system preferences</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Fraud Detection Settings */}
        <div className="card">
          <h3 className="text-lg font-semibold mb-4">Fraud Detection</h3>
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium mb-1">
                Fraud Threshold: {(settings.fraudThreshold * 100).toFixed(0)}%
              </label>
              <input
                type="range"
                min="0"
                max="1"
                step="0.01"
                value={settings.fraudThreshold}
                onChange={(e) => handleChange('fraudThreshold', parseFloat(e.target.value))}
                className="w-full"
              />
              <p className="text-xs text-gray-500 mt-1">
                Transactions above this threshold will be flagged as fraudulent
              </p>
            </div>
            <div>
              <label className="block text-sm font-medium mb-1">
                Alert Retention (days)
              </label>
              <input
                type="number"
                min="1"
                max="365"
                value={settings.alertRetentionDays}
                onChange={(e) => handleChange('alertRetentionDays', parseInt(e.target.value))}
                className="w-full px-3 py-2 border rounded-lg"
              />
            </div>
          </div>
        </div>

        {/* Notification Settings */}
        <div className="card">
          <h3 className="text-lg font-semibold mb-4">Notifications</h3>
          <div className="space-y-3">
            <label className="flex items-center justify-between cursor-pointer">
              <span>Email Notifications</span>
              <input
                type="checkbox"
                checked={settings.emailNotifications}
                onChange={(e) => handleChange('emailNotifications', e.target.checked)}
                className="toggle"
              />
            </label>
            <label className="flex items-center justify-between cursor-pointer">
              <span>WebSocket Real-time Alerts</span>
              <input
                type="checkbox"
                checked={settings.webSocketEnabled}
                onChange={(e) => handleChange('webSocketEnabled', e.target.checked)}
                className="toggle"
              />
            </label>
            <label className="flex items-center justify-between cursor-pointer">
              <span>Auto-resolve Low Risk Alerts</span>
              <input
                type="checkbox"
                checked={settings.autoResolveAlerts}
                onChange={(e) => handleChange('autoResolveAlerts', e.target.checked)}
                className="toggle"
              />
            </label>
          </div>
        </div>

        {/* Appearance */}
        <div className="card">
          <h3 className="text-lg font-semibold mb-4">Appearance</h3>
          <div className="space-y-3">
            <div>
              <label className="block text-sm font-medium mb-1">Theme</label>
              <div className="flex gap-2">
                <button
                  onClick={() => handleChange('theme', 'light')}
                  className={`flex-1 py-2 border rounded-lg ${settings.theme === 'light' ? 'bg-blue-500 text-white' : ''}`}
                >
                  <i className="fas fa-sun mr-2"></i>
                  Light
                </button>
                <button
                  onClick={() => handleChange('theme', 'dark')}
                  className={`flex-1 py-2 border rounded-lg ${settings.theme === 'dark' ? 'bg-blue-500 text-white' : ''}`}
                >
                  <i className="fas fa-moon mr-2"></i>
                  Dark
                </button>
              </div>
            </div>
          </div>
        </div>

        {/* System Info */}
        <div className="card">
          <h3 className="text-lg font-semibold mb-4">System Information</h3>
          <div className="space-y-2 text-sm">
            <div className="flex justify-between">
              <span className="text-gray-500">Version</span>
              <span>1.0.0</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-500">API Status</span>
              <span className="text-green-500">● Online</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-500">Database</span>
              <span className="text-green-500">● Connected</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-500">Redis Cache</span>
              <span className="text-green-500">● Connected</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-500">Kafka</span>
              <span className="text-green-500">● Connected</span>
            </div>
          </div>
        </div>
      </div>

      {/* Save Button */}
      <div className="flex justify-end">
        <button
          onClick={saveSettings}
          disabled={saving}
          className="px-6 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 disabled:opacity-50"
        >
          {saving ? (
            <>
              <i className="fas fa-spinner fa-spin mr-2"></i>
              Saving...
            </>
          ) : (
            <>
              <i className="fas fa-save mr-2"></i>
              Save Settings
            </>
          )}
        </button>
      </div>
    </div>
  );
};

export default Settings;