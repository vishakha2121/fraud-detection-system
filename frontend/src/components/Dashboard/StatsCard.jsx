import React from 'react';

const StatsCard = ({ title, value, change, icon, color, isLoading }) => {
  const getColorClasses = () => {
    switch (color) {
      case 'blue':
        return 'bg-blue-500';
      case 'green':
        return 'bg-green-500';
      case 'red':
        return 'bg-red-500';
      case 'yellow':
        return 'bg-yellow-500';
      case 'purple':
        return 'bg-purple-500';
      default:
        return 'bg-blue-500';
    }
  };

  const getChangeColor = () => {
    if (!change) return 'text-gray-500';
    return change > 0 ? 'text-green-500' : 'text-red-500';
  };

  if (isLoading) {
    return (
      <div className="card animate-pulse">
        <div className="h-32 bg-gray-200 dark:bg-gray-700 rounded-lg"></div>
      </div>
    );
  }

  return (
    <div className="card hover:transform hover:-translate-y-1 transition-all duration-300">
      <div className="flex items-center justify-between mb-4">
        <div className={`w-12 h-12 ${getColorClasses()} bg-opacity-10 rounded-lg flex items-center justify-center`}>
          <i className={`${icon} text-2xl ${getColorClasses()}`}></i>
        </div>
        <span className={`text-sm font-medium ${getChangeColor()}`}>
          {change !== undefined && (
            <>
              <i className={`fas fa-${change >= 0 ? 'arrow-up' : 'arrow-down'} mr-1`}></i>
              {Math.abs(change)}%
            </>
          )}
        </span>
      </div>
      <h3 className="text-2xl font-bold text-gray-800 dark:text-white">{value}</h3>
      <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">{title}</p>
    </div>
  );
};

export default StatsCard;