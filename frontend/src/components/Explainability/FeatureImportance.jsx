import React, { useState, useEffect } from 'react';

const FeatureImportance = () => {
  const [features, setFeatures] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Mock data for feature importance
    setTimeout(() => {
      setFeatures([
        { feature: 'amount', importance: 0.245 },
        { feature: 'velocity_1h', importance: 0.182 },
        { feature: 'is_high_risk_location', importance: 0.156 },
        { feature: 'amount_to_avg_ratio', importance: 0.123 },
        { feature: 'is_night', importance: 0.098 },
        { feature: 'transaction_type', importance: 0.076 },
        { feature: 'is_new_device', importance: 0.054 },
        { feature: 'payment_method', importance: 0.032 },
        { feature: 'merchant_category', importance: 0.021 },
        { feature: 'day_of_week', importance: 0.013 }
      ]);
      setLoading(false);
    }, 500);
  }, []);

  const getImportanceColor = (importance) => {
    if (importance > 0.15) return 'bg-red-500';
    if (importance > 0.08) return 'bg-orange-500';
    if (importance > 0.04) return 'bg-yellow-500';
    return 'bg-green-500';
  };

  if (loading) {
    return (
      <div className="card">
        <div className="animate-pulse">
          <div className="h-8 bg-gray-200 rounded w-1/3 mb-4"></div>
          {[...Array(8)].map((_, i) => (
            <div key={i} className="h-12 bg-gray-100 rounded mb-2"></div>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="card">
      <div className="flex justify-between items-center mb-4">
        <h3 className="text-lg font-semibold">Feature Importance</h3>
      </div>

      <div className="space-y-3">
        {features.map((feature, idx) => (
          <div key={idx} className="group">
            <div className="flex justify-between text-sm mb-1">
              <span className="font-medium capitalize">{feature.feature.replace(/_/g, ' ')}</span>
              <span className="text-gray-500">{(feature.importance * 100).toFixed(1)}%</span>
            </div>
            <div className="w-full bg-gray-200 rounded-full h-2 overflow-hidden">
              <div
                className={`${getImportanceColor(feature.importance)} h-2 rounded-full transition-all duration-500 group-hover:opacity-80`}
                style={{ width: `${feature.importance * 100}%` }}
              ></div>
            </div>
          </div>
        ))}
      </div>

      <div className="mt-4 pt-3 border-t text-xs text-gray-500">
        <p>Feature importance shows which factors most influence fraud predictions</p>
      </div>
    </div>
  );
};

export default FeatureImportance;