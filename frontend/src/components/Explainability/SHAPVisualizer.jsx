import React, { useState, useEffect } from 'react';

const SHAPVisualizer = ({ transactionId }) => {
  const [shapData, setShapData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [view, setView] = useState('waterfall'); // waterfall, force, summary

  useEffect(() => {
    if (transactionId) {
      fetchSHAPData();
    }
  }, [transactionId]);

  const fetchSHAPData = async () => {
    setLoading(true);
    try {
      const response = await fetch(`/api/explain/${transactionId}`);
      const data = await response.json();
      setShapData(data.data);
    } catch (error) {
      console.error('Error fetching SHAP data:', error);
    } finally {
      setLoading(false);
    }
  };

  const renderWaterfall = () => {
    if (!shapData?.top_contributors) return null;

    const contributors = shapData.top_contributors.slice(0, 8);
    let currentValue = shapData.base_value || 0.5;

    return (
      <div className="space-y-2">
        <div className="text-center mb-4">
          <p className="text-sm text-gray-500">Base Value: {(shapData.base_value * 100).toFixed(1)}%</p>
          <p className="text-2xl font-bold">Final: {(shapData.prediction * 100).toFixed(1)}%</p>
        </div>
        {contributors.map((contributor, idx) => {
          const newValue = currentValue + contributor.shap_value;
          const isPositive = contributor.shap_value > 0;
          
          return (
            <div key={idx} className="relative">
              <div className="flex items-center justify-between text-sm mb-1">
                <span>{contributor.feature}</span>
                <span className={isPositive ? 'text-red-600' : 'text-green-600'}>
                  {isPositive ? '+' : ''}{(contributor.shap_value * 100).toFixed(1)}%
                </span>
              </div>
              <div className="relative h-8 bg-gray-100 rounded overflow-hidden">
                <div
                  className={`absolute h-full ${isPositive ? 'bg-red-500' : 'bg-green-500'} opacity-75`}
                  style={{
                    left: `${Math.min(currentValue, newValue) * 100}%`,
                    width: `${Math.abs(contributor.shap_value) * 100}%`
                  }}
                ></div>
                <div
                  className="absolute w-0.5 h-full bg-gray-700"
                  style={{ left: `${currentValue * 100}%` }}
                ></div>
              </div>
              {currentValue = newValue}
            </div>
          );
        })}
      </div>
    );
  };

  const renderForce = () => {
    if (!shapData?.top_contributors) return null;

    const positive = shapData.top_contributors.filter(c => c.shap_value > 0);
    const negative = shapData.top_contributors.filter(c => c.shap_value < 0);

    return (
      <div>
        <div className="mb-6">
          <div className="flex justify-between mb-2">
            <span className="text-sm text-gray-500">Risk Decreasing</span>
            <span className="text-sm text-gray-500">Risk Increasing</span>
          </div>
          <div className="relative h-16 bg-gradient-to-r from-green-500 via-yellow-500 to-red-500 rounded-lg">
            <div
              className="absolute top-1/2 transform -translate-y-1/2 w-0.5 h-12 bg-white"
              style={{ left: `${shapData.prediction * 100}%` }}
            ></div>
            <div
              className="absolute -top-2 transform -translate-x-1/2 text-xs font-bold"
              style={{ left: `${shapData.prediction * 100}%` }}
            >
              {(shapData.prediction * 100).toFixed(0)}%
            </div>
          </div>
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div>
            <h4 className="text-sm font-semibold mb-2 text-green-600">Decreases Risk</h4>
            <div className="space-y-1">
              {negative.slice(0, 5).map((c, idx) => (
                <div key={idx} className="flex justify-between text-sm">
                  <span>{c.feature}</span>
                  <span className="text-green-600">{(c.shap_value * 100).toFixed(1)}%</span>
                </div>
              ))}
            </div>
          </div>
          <div>
            <h4 className="text-sm font-semibold mb-2 text-red-600">Increases Risk</h4>
            <div className="space-y-1">
              {positive.slice(0, 5).map((c, idx) => (
                <div key={idx} className="flex justify-between text-sm">
                  <span>{c.feature}</span>
                  <span className="text-red-600">+{(c.shap_value * 100).toFixed(1)}%</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    );
  };

  const renderSummary = () => {
    return (
      <div className="space-y-4">
        <div className="p-4 bg-blue-50 rounded-lg">
          <p className="text-sm text-blue-800">{shapData?.summary || 'No summary available'}</p>
        </div>
        <div>
          <h4 className="font-semibold mb-3">All Feature Contributions</h4>
          <div className="space-y-2">
            {shapData?.all_contributors?.map((contributor, idx) => (
              <div key={idx} className="flex items-center justify-between p-2 bg-gray-50 rounded">
                <span className="text-sm">{contributor.feature}</span>
                <div className="flex items-center gap-3">
                  <div className="w-32 bg-gray-200 rounded-full h-1.5">
                    <div
                      className={`h-1.5 rounded-full ${contributor.shap_value > 0 ? 'bg-red-500' : 'bg-green-500'}`}
                      style={{ width: `${Math.min(1, Math.abs(contributor.shap_value) * 2) * 100}%` }}
                    ></div>
                  </div>
                  <span className={`text-sm font-mono ${contributor.shap_value > 0 ? 'text-red-600' : 'text-green-600'}`}>
                    {contributor.shap_value > 0 ? '+' : ''}{contributor.shap_value.toFixed(3)}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    );
  };

  if (loading) {
    return (
      <div className="card text-center py-8">
        <div className="spinner mx-auto"></div>
        <p className="text-gray-500 mt-3">Loading SHAP explanation...</p>
      </div>
    );
  }

  if (!shapData) {
    return (
      <div className="card text-center py-8">
        <i className="fas fa-chart-line text-4xl text-gray-400 mb-3"></i>
        <p className="text-gray-500">No explanation available for this transaction</p>
      </div>
    );
  }

  return (
    <div className="card">
      <div className="flex justify-between items-center mb-4">
        <h3 className="text-lg font-semibold">SHAP Model Explanation</h3>
        <div className="flex gap-2">
          <button
            onClick={() => setView('waterfall')}
            className={`px-3 py-1 text-sm rounded ${view === 'waterfall' ? 'bg-blue-500 text-white' : 'bg-gray-100'}`}
          >
            Waterfall
          </button>
          <button
            onClick={() => setView('force')}
            className={`px-3 py-1 text-sm rounded ${view === 'force' ? 'bg-blue-500 text-white' : 'bg-gray-100'}`}
          >
            Force Plot
          </button>
          <button
            onClick={() => setView('summary')}
            className={`px-3 py-1 text-sm rounded ${view === 'summary' ? 'bg-blue-500 text-white' : 'bg-gray-100'}`}
          >
            Summary
          </button>
        </div>
      </div>

      {view === 'waterfall' && renderWaterfall()}
      {view === 'force' && renderForce()}
      {view === 'summary' && renderSummary()}
    </div>
  );
};

export default SHAPVisualizer;