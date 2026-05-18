import React, { useState, useEffect } from 'react';
import { api } from '../services/api';

const ModelMonitor = () => {
  const [modelInfo, setModelInfo] = useState(null);
  const [metrics, setMetrics] = useState(null);
  const [confusionMatrix, setConfusionMatrix] = useState(null);
  const [training, setTraining] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchModelData();
  }, []);

  const fetchModelData = async () => {
    setLoading(true);
    try {
      const [infoRes, metricsRes, confusionRes] = await Promise.all([
        api.get('/model/info'),
        api.get('/model/metrics'),
        api.get('/model/confusion-matrix')
      ]);

      if (infoRes.data.success) setModelInfo(infoRes.data.data);
      if (metricsRes.data.success) setMetrics(metricsRes.data.data);
      if (confusionRes.data.success) setConfusionMatrix(confusionRes.data.data);
    } catch (error) {
      console.error('Error fetching model data:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleRetrain = async () => {
    setTraining(true);
    try {
      const response = await api.post('/model/retrain');
      if (response.data.success) {
        alert('Model retraining started! This may take a few minutes.');
        setTimeout(() => fetchModelData(), 5000);
      }
    } catch (error) {
      console.error('Error retraining model:', error);
      alert('Error retraining model. Check logs.');
    } finally {
      setTraining(false);
    }
  };

  const handleUpdateThreshold = async (threshold) => {
    try {
      await api.put('/model/threshold', { threshold_value: threshold });
      await fetchModelData();
    } catch (error) {
      console.error('Error updating threshold:', error);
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
          <h1 className="text-2xl font-bold text-gray-800 dark:text-white">Model Monitor</h1>
          <p className="text-gray-500 dark:text-gray-400">Monitor ML model performance</p>
        </div>
        <button
          onClick={handleRetrain}
          disabled={training}
          className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 disabled:opacity-50"
        >
          {training ? (
            <>
              <i className="fas fa-spinner fa-spin mr-2"></i>
              Training...
            </>
          ) : (
            <>
              <i className="fas fa-sync-alt mr-2"></i>
              Retrain Model
            </>
          )}
        </button>
      </div>

      {/* Model Info */}
      {modelInfo && (
        <div className="card">
          <h3 className="text-lg font-semibold mb-4">Model Information</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <p className="text-sm text-gray-500">Model Name</p>
              <p className="font-semibold">{modelInfo.model_name}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500">Version</p>
              <p className="font-semibold">{modelInfo.version}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500">Last Trained</p>
              <p className="font-semibold">{modelInfo.last_trained ? new Date(modelInfo.last_trained).toLocaleString() : 'Never'}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500">Fraud Threshold</p>
              <div className="flex items-center gap-2">
                <span className="font-semibold">{modelInfo.fraud_threshold}</span>
                <input
                  type="range"
                  min="0"
                  max="1"
                  step="0.05"
                  defaultValue={modelInfo.fraud_threshold}
                  onChange={(e) => handleUpdateThreshold(parseFloat(e.target.value))}
                  className="flex-1"
                />
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Performance Metrics */}
      {metrics && (
        <div className="card">
          <h3 className="text-lg font-semibold mb-4">Performance Metrics</h3>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div className="text-center">
              <p className="text-2xl font-bold text-green-600">{(metrics.accuracy * 100).toFixed(1)}%</p>
              <p className="text-sm text-gray-500">Accuracy</p>
            </div>
            <div className="text-center">
              <p className="text-2xl font-bold text-blue-600">{(metrics.precision * 100).toFixed(1)}%</p>
              <p className="text-sm text-gray-500">Precision</p>
            </div>
            <div className="text-center">
              <p className="text-2xl font-bold text-yellow-600">{(metrics.recall * 100).toFixed(1)}%</p>
              <p className="text-sm text-gray-500">Recall</p>
            </div>
            <div className="text-center">
              <p className="text-2xl font-bold text-purple-600">{(metrics.f1_score * 100).toFixed(1)}%</p>
              <p className="text-sm text-gray-500">F1 Score</p>
            </div>
          </div>
        </div>
      )}

      {/* Confusion Matrix */}
      {confusionMatrix && (
        <div className="card">
          <h3 className="text-lg font-semibold mb-4">Confusion Matrix</h3>
          <div className="grid grid-cols-2 gap-4 max-w-md mx-auto">
            <div className="text-center p-4 bg-green-50 rounded-lg">
              <p className="text-2xl font-bold text-green-600">{confusionMatrix.true_negative}</p>
              <p className="text-sm text-gray-500">True Negative</p>
            </div>
            <div className="text-center p-4 bg-red-50 rounded-lg">
              <p className="text-2xl font-bold text-red-600">{confusionMatrix.false_positive}</p>
              <p className="text-sm text-gray-500">False Positive</p>
            </div>
            <div className="text-center p-4 bg-red-50 rounded-lg">
              <p className="text-2xl font-bold text-red-600">{confusionMatrix.false_negative}</p>
              <p className="text-sm text-gray-500">False Negative</p>
            </div>
            <div className="text-center p-4 bg-green-50 rounded-lg">
              <p className="text-2xl font-bold text-green-600">{confusionMatrix.true_positive}</p>
              <p className="text-sm text-gray-500">True Positive</p>
            </div>
          </div>
        </div>
      )}

      {/* Feature Count */}
      {modelInfo && (
        <div className="card">
          <h3 className="text-lg font-semibold mb-4">Features Used</h3>
          <div className="flex flex-wrap gap-2">
            {modelInfo.features_used?.map((feature, idx) => (
              <span key={idx} className="px-2 py-1 bg-gray-100 rounded-full text-xs">
                {feature}
              </span>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default ModelMonitor;