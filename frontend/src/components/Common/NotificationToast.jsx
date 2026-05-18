import React, { useState, useEffect } from 'react';

const NotificationToast = ({ notifications, onClose }) => {
  const [visibleToasts, setVisibleToasts] = useState([]);

  useEffect(() => {
    // Add new notifications to visible toasts
    if (notifications && notifications.length > 0) {
      const newToasts = notifications.map(notif => ({
        ...notif,
        id: Date.now() + Math.random(),
        exiting: false
      }));
      setVisibleToasts(prev => [...newToasts, ...prev].slice(0, 5));
    }
  }, [notifications]);

  const removeToast = (id) => {
    setVisibleToasts(prev => prev.map(t => 
      t.id === id ? { ...t, exiting: true } : t
    ));
    setTimeout(() => {
      setVisibleToasts(prev => prev.filter(t => t.id !== id));
      if (onClose) onClose(id);
    }, 300);
  };

  const getIcon = (type) => {
    switch (type) {
      case 'success':
        return <i className="fas fa-check-circle text-green-500"></i>;
      case 'error':
        return <i className="fas fa-exclamation-circle text-red-500"></i>;
      case 'warning':
        return <i className="fas fa-exclamation-triangle text-yellow-500"></i>;
      case 'info':
      default:
        return <i className="fas fa-info-circle text-blue-500"></i>;
    }
  };

  const getBgColor = (type) => {
    switch (type) {
      case 'success': return 'border-l-green-500';
      case 'error': return 'border-l-red-500';
      case 'warning': return 'border-l-yellow-500';
      default: return 'border-l-blue-500';
    }
  };

  return (
    <div className="fixed bottom-4 right-4 z-50 space-y-2">
      {visibleToasts.map((toast) => (
        <div
          key={toast.id}
          className={`max-w-sm w-full bg-white dark:bg-gray-800 rounded-lg shadow-xl border-l-4 ${getBgColor(toast.type)} overflow-hidden transition-all duration-300 ${
            toast.exiting ? 'opacity-0 transform translate-x-full' : 'opacity-100 transform translate-x-0'
          }`}
        >
          <div className="p-4">
            <div className="flex items-start">
              <div className="flex-shrink-0">
                {getIcon(toast.type)}
              </div>
              <div className="ml-3 flex-1">
                {toast.title && (
                  <p className="text-sm font-semibold text-gray-800 dark:text-white">
                    {toast.title}
                  </p>
                )}
                <p className="text-sm text-gray-600 dark:text-gray-300">
                  {toast.message}
                </p>
              </div>
              <button
                onClick={() => removeToast(toast.id)}
                className="ml-4 flex-shrink-0 text-gray-400 hover:text-gray-500"
              >
                <i className="fas fa-times"></i>
              </button>
            </div>
          </div>
          <div className="h-1 bg-gray-100">
            <div
              className={`h-full ${toast.type === 'success' ? 'bg-green-500' : toast.type === 'error' ? 'bg-red-500' : 'bg-blue-500'} animate-progress`}
              style={{ animationDuration: '5s' }}
            ></div>
          </div>
        </div>
      ))}
    </div>
  );
};

export default NotificationToast;