import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Header from './components/Layout/Header';
import Sidebar from './components/Layout/Sidebar';
import Footer from './components/Layout/Footer';
import Dashboard from './pages/Dashboard';
import Transactions from './pages/Transactions';
import Alerts from './pages/Alerts';
import Analytics from './pages/Analytics';
import ModelMonitor from './pages/ModelMonitor';
import Settings from './pages/Settings';
import ErrorBoundary from './components/Common/ErrorBoundary';
import NotificationToast from './components/Common/NotificationToast';
import { AlertProvider } from './context/AlertContext';
import { TransactionProvider } from './context/TransactionContext';
import './App.css';

function App() {
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [notifications, setNotifications] = useState([]);

  useEffect(() => {
    // Load theme from localStorage
    const savedTheme = localStorage.getItem('app_theme');
    if (savedTheme) {
      document.documentElement.setAttribute('data-theme', savedTheme);
    }

    // Check system preference
    if (!savedTheme && window.matchMedia('(prefers-color-scheme: dark)').matches) {
      document.documentElement.setAttribute('data-theme', 'dark');
    }
  }, []);

  const toggleSidebar = () => {
    setSidebarOpen(!sidebarOpen);
  };

  const addNotification = (notification) => {
    setNotifications(prev => [...prev, { id: Date.now(), ...notification }]);
    setTimeout(() => {
      setNotifications(prev => prev.filter(n => n.id !== notification.id));
    }, 5000);
  };

  return (
    <ErrorBoundary>
      <AlertProvider>
        <TransactionProvider>
          <Router>
            <div className="app">
              <Header toggleSidebar={toggleSidebar} isSidebarOpen={sidebarOpen} />
              <div className="flex">
                <Sidebar isOpen={sidebarOpen} />
                <main 
                  className={`flex-1 transition-all duration-300 ${
                    sidebarOpen ? 'ml-64' : 'ml-20'
                  }`}
                >
                  <div className="p-6 min-h-screen">
                    <Routes>
                      <Route path="/" element={<Dashboard />} />
                      <Route path="/dashboard" element={<Dashboard />} />
                      <Route path="/transactions" element={<Transactions />} />
                      <Route path="/alerts" element={<Alerts />} />
                      <Route path="/analytics" element={<Analytics />} />
                      <Route path="/model-monitor" element={<ModelMonitor />} />
                      <Route path="/settings" element={<Settings />} />
                    </Routes>
                  </div>
                  <Footer />
                </main>
              </div>
              <NotificationToast 
                notifications={notifications} 
                onClose={(id) => setNotifications(prev => prev.filter(n => n.id !== id))}
              />
            </div>
          </Router>
        </TransactionProvider>
      </AlertProvider>
    </ErrorBoundary>
  );
}

export default App;