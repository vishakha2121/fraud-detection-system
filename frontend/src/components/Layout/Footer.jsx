import React from 'react';

const Footer = () => {
  const currentYear = new Date().getFullYear();

  return (
    <footer className="footer py-4 px-6 border-t border-gray-200 dark:border-gray-700">
      <div className="flex flex-col md:flex-row justify-between items-center gap-4">
        {/* Copyright */}
        <div className="text-sm text-gray-500 dark:text-gray-400">
          © {currentYear} Fraud Detection System. All rights reserved.
        </div>

        {/* Links */}
        <div className="flex gap-6">
          <a href="#" className="text-sm text-gray-500 hover:text-blue-500 transition-colors">
            Privacy Policy
          </a>
          <a href="#" className="text-sm text-gray-500 hover:text-blue-500 transition-colors">
            Terms of Service
          </a>
          <a href="#" className="text-sm text-gray-500 hover:text-blue-500 transition-colors">
            Documentation
          </a>
          <a href="#" className="text-sm text-gray-500 hover:text-blue-500 transition-colors">
            API Reference
          </a>
        </div>

        {/* Status */}
        <div className="flex items-center gap-2">
          <span className="relative flex h-2 w-2">
            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75"></span>
            <span className="relative inline-flex rounded-full h-2 w-2 bg-green-500"></span>
          </span>
          <span className="text-xs text-gray-500">System Operational</span>
        </div>
      </div>
    </footer>
  );
};

export default Footer;