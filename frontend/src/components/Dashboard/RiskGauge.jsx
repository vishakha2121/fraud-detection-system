import React, { useEffect, useRef } from 'react';
import Chart from 'chart.js/auto';

const RiskGauge = ({ score = 0.65, title = "Overall Risk Score" }) => {
  const chartRef = useRef(null);
  const chartInstance = useRef(null);

  useEffect(() => {
    if (chartRef.current) {
      if (chartInstance.current) {
        chartInstance.current.destroy();
      }

      const ctx = chartRef.current.getContext('2d');
      
      // Create gauge chart
      chartInstance.current = new Chart(ctx, {
        type: 'doughnut',
        data: {
          datasets: [{
            data: [score, 1 - score],
            backgroundColor: [
              score > 0.7 ? '#ef4444' : score > 0.4 ? '#f59e0b' : '#10b981',
              '#e2e8f0'
            ],
            borderWidth: 0,
            circumference: 180,
            rotation: 270,
            cutout: '70%'
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: true,
          plugins: {
            tooltip: { enabled: false },
            legend: { display: false }
          }
        }
      });
    }

    return () => {
      if (chartInstance.current) {
        chartInstance.current.destroy();
      }
    };
  }, [score]);

  const getRiskLevel = () => {
    if (score > 0.7) return { text: 'High Risk', color: 'text-red-600', bg: 'bg-red-100' };
    if (score > 0.4) return { text: 'Medium Risk', color: 'text-yellow-600', bg: 'bg-yellow-100' };
    return { text: 'Low Risk', color: 'text-green-600', bg: 'bg-green-100' };
  };

  const risk = getRiskLevel();

  return (
    <div className="card text-center">
      <h3 className="text-lg font-semibold mb-4">{title}</h3>
      <div className="relative inline-block">
        <canvas ref={chartRef} width="200" height="120" className="w-48"></canvas>
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <span className="text-3xl font-bold">{(score * 100).toFixed(0)}%</span>
          <span className={`text-sm px-2 py-1 rounded-full mt-1 ${risk.bg} ${risk.color}`}>
            {risk.text}
          </span>
        </div>
      </div>
      <div className="mt-4 text-sm text-gray-500">
        <div className="flex justify-between mt-2">
          <span>Low</span>
          <span>Medium</span>
          <span>High</span>
        </div>
        <div className="w-full bg-gray-200 rounded-full h-1.5 mt-1">
          <div className="bg-gradient-to-r from-green-500 via-yellow-500 to-red-500 h-1.5 rounded-full"></div>
        </div>
      </div>
    </div>
  );
};

export default RiskGauge;