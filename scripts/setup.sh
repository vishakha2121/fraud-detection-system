#!/bin/bash
# Setup Script - Initial setup for Fraud Detection System

set -e

echo "========================================="
echo "Fraud Detection System - Setup Script"
echo "========================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_message() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check Python version
check_python() {
    print_message "Checking Python version..."
    if command -v python3 &>/dev/null; then
        PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
        print_message "Python version: $PYTHON_VERSION"
        if [[ $(echo "$PYTHON_VERSION" | cut -d'.' -f2) -lt 9 ]]; then
            print_warning "Python 3.9+ recommended"
        fi
    else
        print_error "Python 3 not found. Please install Python 3.9+"
        exit 1
    fi
}

# Check Node.js version
check_node() {
    print_message "Checking Node.js version..."
    if command -v node &>/dev/null; then
        NODE_VERSION=$(node --version)
        print_message "Node.js version: $NODE_VERSION"
    else
        print_error "Node.js not found. Please install Node.js 16+"
        exit 1
    fi
}

# Check Docker
check_docker() {
    print_message "Checking Docker..."
    if command -v docker &>/dev/null; then
        DOCKER_VERSION=$(docker --version)
        print_message "Docker version: $DOCKER_VERSION"
    else
        print_warning "Docker not found. Some features may not work."
    fi
}

# Create virtual environment
setup_venv() {
    print_message "Creating Python virtual environment..."
    if [ ! -d "venv" ]; then
        python3 -m venv venv
        print_message "Virtual environment created"
    else
        print_warning "Virtual environment already exists"
    fi
}

# Install backend dependencies
install_backend() {
    print_message "Installing backend dependencies..."
    source venv/bin/activate
    pip install --upgrade pip
    pip install -r backend/requirements.txt
    print_message "Backend dependencies installed"
}

# Install frontend dependencies
install_frontend() {
    print_message "Installing frontend dependencies..."
    cd frontend
    npm install
    cd ..
    print_message "Frontend dependencies installed"
}

# Create necessary directories
create_directories() {
    print_message "Creating necessary directories..."
    mkdir -p logs
    mkdir -p backend/app/ml/saved_models
    mkdir -p backend/logs
    mkdir -p frontend/build
    print_message "Directories created"
}

# Copy environment files
setup_env() {
    print_message "Setting up environment files..."
    if [ ! -f "backend/.env" ]; then
        cp backend/.env.example backend/.env
        print_message "Backend .env file created"
    fi
    
    if [ ! -f "frontend/.env" ]; then
        cp frontend/.env.example frontend/.env
        print_message "Frontend .env file created"
    fi
}

# Initialize database
init_database() {
    print_message "Initializing database..."
    source venv/bin/activate
    cd backend
    python -c "from app.utils.database import init_db; init_db()"
    cd ..
    print_message "Database initialized"
}

# Train initial models
train_models() {
    print_message "Training initial ML models..."
    source venv/bin/activate
    cd backend
    python -c "from app.ml.train_xgboost import train_xgboost_model; train_xgboost_model()"
    python -c "from app.ml.train_lightgbm import train_lightgbm_model; train_lightgbm_model()"
    cd ..
    print_message "Models trained successfully"
}

# Main execution
main() {
    print_message "Starting setup process..."
    
    check_python
    check_node
    check_docker
    setup_venv
    install_backend
    install_frontend
    create_directories
    setup_env
    init_database
    train_models
    
    print_message "========================================="
    print_message "Setup completed successfully!"
    print_message "========================================="
    print_message "Next steps:"
    print_message "1. Start backend: cd backend && python run.py run"
    print_message "2. Start frontend: cd frontend && npm start"
    print_message "3. Access the app at http://localhost:3000"
    print_message "========================================="
}

# Run main function
main