"""
Run Script - Entry point for the fraud detection system
"""

import uvicorn
import sys
import os
from pathlib import Path

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def setup_environment():
    """Setup environment before running"""
    print("Setting up environment...")
    
    # Create required directories
    directories = [
        "logs",
        "backend/app/ml/saved_models",
        "app/ml/saved_models"
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        print(f"Created directory: {directory}")
    
    print("Environment setup complete")

def run_server():
    """Run the FastAPI server"""
    from app.config import settings
    
    print("=" * 50)
    print("Starting Fraud Detection System...")
    print(f"API Docs: http://{settings.HOST}:{settings.PORT}/api/docs")
    print(f"Environment: {settings.ENVIRONMENT}")
    print("=" * 50)
    
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level="info"
    )

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Fraud Detection System")
    parser.add_argument(
        "command",
        nargs="?",
        default="run",
        choices=["run", "setup"],
        help="Command to execute"
    )
    
    args = parser.parse_args()
    
    if args.command == "setup":
        setup_environment()
    else:
        setup_environment()
        run_server()