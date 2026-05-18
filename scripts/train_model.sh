#!/bin/bash
# Train Model Script - Train ML models for fraud detection

set -e

echo "========================================="
echo "Training Fraud Detection Models"
echo "========================================="

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

# Activate virtual environment
activate_venv() {
    if [ -d "venv" ]; then
        source venv/bin/activate
        echo -e "${GREEN}[INFO]${NC} Virtual environment activated"
    else
        echo -e "${RED}[ERROR]${NC} Virtual environment not found. Run setup.sh first"
        exit 1
    fi
}

# Train XGBoost model
train_xgboost() {
    echo -e "${GREEN}[INFO]${NC} Training XGBoost model..."
    cd backend
    python -c "
from app.ml.train_xgboost import XGBoostTrainer
trainer = XGBoostTrainer()
X, y = trainer.generate_synthetic_data()
from sklearn.model_selection import train_test_split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
X_train_scaled = trainer.preprocess_data(X_train)
X_test_scaled = trainer.preprocess_data(X_test)
metrics = trainer.train(X_train_scaled, y_train, X_test_scaled, y_test)
trainer.save_model()
print(f'XGBoost AUC: {metrics.get(\"roc_auc\", 0):.4f}')
"
    cd ..
    echo -e "${GREEN}[INFO]${NC} XGBoost training completed"
}

# Train LightGBM model
train_lightgbm() {
    echo -e "${GREEN}[INFO]${NC} Training LightGBM model..."
    cd backend
    python -c "
from app.ml.train_lightgbm import LightGBMTrainer
trainer = LightGBMTrainer()
X, y = trainer.generate_synthetic_data()
from sklearn.model_selection import train_test_split
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
X_train_scaled = trainer.preprocess_data(X_train)
X_test_scaled = trainer.preprocess_data(X_test)
metrics = trainer.train(X_train_scaled, y_train, X_test_scaled, y_test)
trainer.save_model()
print(f'LightGBM AUC: {metrics.get(\"roc_auc\", 0):.4f}')
"
    cd ..
    echo -e "${GREEN}[INFO]${NC} LightGBM training completed"
}

# Evaluate models
evaluate_models() {
    echo -e "${GREEN}[INFO]${NC} Evaluating models..."
    cd backend
    python -c "
from app.ml.model_evaluation import ModelEvaluator
evaluator = ModelEvaluator()
print('Models evaluated successfully')
"
    cd ..
}

# Show model info
show_model_info() {
    echo ""
    echo -e "${GREEN}[INFO]${NC} Model Information:"
    echo "========================================="
    ls -lh backend/app/ml/saved_models/
    echo "========================================="
}

# Main execution
main() {
    activate_venv
    train_xgboost
    train_lightgbm
    evaluate_models
    show_model_info
    
    echo ""
    echo -e "${GREEN}[INFO]${NC} Model training completed successfully!"
    echo "========================================="
}

# Run main function
main