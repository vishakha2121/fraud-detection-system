# Frontend Dockerfile for Fraud Detection System
# Multi-stage build for production and development

# ============================================
# Stage 1: Development
# ============================================
FROM node:18-alpine AS development

# Set working directory
WORKDIR /app

# Install dependencies
COPY frontend/package*.json ./
RUN npm ci

# Copy application code
COPY frontend/ .

# Expose port
EXPOSE 3000

# Development command
CMD ["npm", "start"]

# ============================================
# Stage 2: Builder (for production)
# ============================================
FROM node:18-alpine AS builder

WORKDIR /app

# Copy package files
COPY frontend/package*.json ./

# Install dependencies
RUN npm ci

# Copy source code
COPY frontend/ .

# Build the app
RUN npm run build

# ============================================
# Stage 3: Production (using nginx)
# ============================================
FROM nginx:alpine AS production

# Copy nginx configuration
COPY docker/nginx/nginx.conf /etc/nginx/nginx.conf

# Copy built assets from builder
COPY --from=builder /app/build /usr/share/nginx/html

# Copy custom entrypoint
COPY docker/nginx/docker-entrypoint.sh /docker-entrypoint.sh
RUN chmod +x /docker-entrypoint.sh

# Expose port
EXPOSE 80

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=10s --retries=3 \
    CMD curl -f http://localhost/ || exit 1

# Entrypoint
ENTRYPOINT ["/docker-entrypoint.sh"]
CMD ["nginx", "-g", "daemon off;"]

# ============================================
# Stage 4: Testing
# ============================================
FROM node:18-alpine AS testing

WORKDIR /app

# Copy package files
COPY frontend/package*.json ./
RUN npm ci

# Copy source code
COPY frontend/ .

# Run tests
CMD ["npm", "test"]