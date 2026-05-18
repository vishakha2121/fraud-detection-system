import React from 'react';
import { NavLink } from 'react-router-dom';

const Sidebar = ({ isOpen }) => {
  const menuItems = [
    { path: '/', icon: 'fas fa-tachometer-alt', label: 'Dashboard', color: 'text-blue-500' },
    { path: '/transactions', icon: 'fas fa-exchange-alt', label: 'Transactions', color: 'text-green-500' },
    { path: '/alerts', icon: 'fas fa-bell', label: 'Alerts', color: 'text-red-500' },
    { path: '/analytics', icon: 'fas fa-chart-line', label: 'Analytics', color: 'text-purple-500' },
    { path: '/model-monitor', icon: 'fas fa-brain', label: 'Model Monitor', color: 'text-indigo-500' },
    { path: '/settings', icon: 'fas fa-cog', label: 'Settings', color: 'text-gray-500' },
  ];

  return (
    <aside className={`sidebar fixed left-0 top-0 h-full z-40 transition-all duration-300 ${isOpen ? 'w-64' : 'w-20'}`}>
      <div className="flex flex-col h-full">
        {/* Logo Area */}
        <div className="flex items-center justify-center h-16 border-b border-gray-200 dark:border-gray-700">
          {isOpen ? (
            <div className="flex items-center gap-2">
              <i className="fas fa-shield-alt text-2xl text-blue-500"></i>
              <span className="font-bold text-lg">FraudDetect</span>
            </div>
          ) : (
            <i className="fas fa-shield-alt text-2xl text-blue-500"></i>
          )}
        </div>

        {/* Navigation Menu */}
        <nav className="flex-1 py-6">
          <ul className="space-y-2">
            {menuItems.map((item) => (
              <li key={item.path}>
                <NavLink
                  to={item.path}
                  className={({ isActive }) =>
                    `flex items-center ${isOpen ? 'px-4' : 'justify-center'} py-3 mx-2 rounded-lg transition-colors ${
                      isActive
                        ? 'bg-blue-50 dark:bg-blue-900/30 text-blue-600 dark:text-blue-400'
                        : 'text-gray-600 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-800'
                    }`
                  }
                >
                  <i className={`${item.icon} text-xl ${item.color}`}></i>
                  {isOpen && <span className="ml-3">{item.label}</span>}
                </NavLink>
              </li>
            ))}
          </ul>
        </nav>

        {/* Bottom Section */}
        <div className="p-4 border-t border-gray-200 dark:border-gray-700">
          <div className={`flex ${isOpen ? 'justify-start' : 'justify-center'}`}>
            <div className="flex items-center gap-3">
              <div className="w-8 h-8 rounded-full bg-gray-200 dark:bg-gray-700 flex items-center justify-center">
                <i className="fas fa-headset text-sm"></i>
              </div>
              {isOpen && (
                <div>
                  <p className="text-xs font-semibold">Support</p>
                  <p className="text-xs text-gray-500">24/7 Available</p>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </aside>
  );
};

export default Sidebar;