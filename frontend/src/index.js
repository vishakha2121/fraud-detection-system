import React from 'react';
import ReactDOM from 'react-dom/client';
import './index.css';
import App from './App';

// Import global styles
import './assets/styles/global.css';
import './assets/styles/theme.css';

// Register service worker for PWA (optional)
if ('serviceWorker' in navigator) {
  window.addEventListener('load', () => {
    navigator.serviceWorker.register('/service-worker.js').catch(err => {
      console.error('ServiceWorker registration failed:', err);
    });
  });
}

const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);