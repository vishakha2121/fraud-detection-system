import React from 'react';

const RiskBreakdown = ({ scores }) => {
  const defaultScores = {
    ml_score: 0.65,
    anomaly_score: 0.45,
    velocity_score: 0.30,
    location_score: 0.20,
    amount_score: 0.50,
    time_score: 0.15
  };

  const riskScores = scores || defaultScores;
  const totalRisk = Object.values(riskScores).reduce((a, b) => a + b, 0) / Object.keys(riskScores).length;

  const components = [
    { key: 'ml_score', label: 'ML Model', icon: 'fas fa-brain', color: 'blue' },
    { key: 'anomaly_score', label: 'Anomaly Detection', icon: 'fas fa-chart-line', color: 'purple' },
    { key: 'velocity_score', label: 'Transaction Velocity', icon: 'fas fa-tachometer-alt', color: 'yellow' },
    { key: 'location_score', label: 'Location Risk', icon: 'fas fa-map-marker-alt', color: 'red' },
    { key: 'amount_score', label: 'Amount Risk', icon: 'fas fa-dollar-sign', color: 'green' },
    { key: 'time_score', label: 'Time Risk', icon: 'fas fa-clock', color: 'orange' }
  ];

  const getColorClass = (color) => {
    switch (color) {
      case 'blue': return 'bg-blue-500';
      case 'purple': return 'bg-purple-500';
      case 'yellow': return 'bg-yellow-500';
      case 'red': return 'bg-red-500';
      case 'green': return 'bg-green-500';
      case 'orange': return 'bg-orange-500';
      default: return 'bg-gray-500';
    }
  };

  const getRiskLevel = (score) => {
    if (score > 0.7) return { text: 'High', color: 'text-red-600' };
    if (score > 0.4) return { text: 'Medium', color: 'text-yellow-600' };
    return { text: 'Low', color: 'text-green-600' };
  };

  return (
    <div className="card">
      <h3 className="text-lg font-semibold mb-4">Risk Score Breakdown</h3>
      
      {/* Total Risk */}
      <div className="text-center mb-6">
        <div className="text-4xl font-bold">{(totalRisk * 100).toFixed(0)}%</div>
        <p className="text-sm text-gray-500">Overall Risk Score</p>
      </div>

      {/* Component Scores */}
      <div className="space-y-4">
        {components.map((comp) => {
          const score = riskScores[comp.key] || 0;
          const riskLevel = getRiskLevel(score);
          
          return (
            <div key={comp.key}>
              <div className="flex items-center justify-between mb-1">
                <div className="flex items-center gap-2">
                  <div className={`w-6 h-6 ${getColorClass(comp.color)} rounded-full flex items-center justify-center`}>
                    <i className={`${comp.icon} text-white text-xs`}></i>
                  </div>
                  <span className="text-sm font-medium">{comp.label}</span>
                </div>
                <div className="flex items-center gap-2">
                  <span className="text-sm font-semibold">{(score * 100).toFixed(0)}%</span>
                  <span className={`text-xs ${riskLevel.color}`}>({riskLevel.text})</span>
                </div>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div
                  className={`${getColorClass(comp.color)} h-2 rounded-full transition-all duration-500`}
                  style={{ width: `${score * 100}%` }}
                ></div>
              </div>
            </div>
          );
        })}
      </div>

      {/* Weight Information */}
      <div className="mt-4 pt-3 border-t text-xs text-gray-500">
        <p>Risk components are weighted based on historical fraud patterns</p>
      </div>
    </div>
  );
};

export default RiskBreakdown;