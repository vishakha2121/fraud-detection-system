#!/bin/sh
# Docker entrypoint script for Nginx

set -e

echo "========================================="
echo "Fraud Detection System - Nginx Server"
echo "========================================="
echo "Starting Nginx with configuration..."
echo ""

# Check if configuration is valid
nginx -t

# Start Nginx
exec "$@"