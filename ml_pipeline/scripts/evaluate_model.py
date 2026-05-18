#!/usr/bin/env python3
"""
Evaluate Model - Comprehensive model evaluation for fraud detection
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, roc_curve, confusion_matrix, classification_report,
    precision_recall_curve, average_precision_score
)
import joblib
import argparse
import os
import sys
import json
from datetime import datetime

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def load_model(model_path: str):
    """Load trained model from disk"""
    print(f"Loading model from {model_path}...")
    model = joblib.load(model_path)
    print(f"✅ Model loaded successfully")
    return model

def load_test_data(data_dir: str = "../data/processed/"):
    """Load test data"""
    print(f"Loading test data from {data_dir}...")
    
    X_test = pd.read_csv(f"{data_dir}/X_test.csv")
    y_test = pd.read_csv(f"{data_dir}/y_test.csv").values.ravel()
    
    print(f"✅ Loaded {len(X_test)} test samples")
    return X_test, y_test

def evaluate_model(model, X_test, y_test, model_name: str = "Model"):
    """Evaluate model performance"""
    print(f"\n📊 Evaluating {model_name}...")
    print("=" * 50)
    
    # Make predictions
    y_pred = model.predict(X_test)
    y_pred_proba = model.predict_proba(X_test)[:, 1]
    
    # Calculate metrics
    accuracy = accuracy_score(y_test, y_pred)
    precision = precision_score(y_test, y_pred)
    recall = recall_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred)
    roc_auc = roc_auc_score(y_test, y_pred_proba)
    avg_precision = average_precision_score(y_test, y_pred_proba)
    
    metrics = {
        'accuracy': accuracy,
        'precision': precision,
        'recall': recall,
        'f1_score': f1,
        'roc_auc': roc_auc,
        'average_precision': avg_precision
    }
    
    print(f"\n📈 Performance Metrics:")
    print(f"  Accuracy:  {accuracy:.4f} ({accuracy*100:.2f}%)")
    print(f"  Precision: {precision:.4f} ({precision*100:.2f}%)")
    print(f"  Recall:    {recall:.4f} ({recall*100:.2f}%)")
    print(f"  F1 Score:  {f1:.4f} ({f1*100:.2f}%)")
    print(f"  ROC-AUC:   {roc_auc:.4f} ({roc_auc*100:.2f}%)")
    print(f"  Avg Prec:  {avg_precision:.4f} ({avg_precision*100:.2f}%)")
    
    # Confusion matrix
    cm = confusion_matrix(y_test, y_pred)
    tn, fp, fn, tp = cm.ravel()
    
    print(f"\n📊 Confusion Matrix:")
    print(f"  True Negatives:  {tn:,}")
    print(f"  False Positives: {fp:,}")
    print(f"  False Negatives: {fn:,}")
    print(f"  True Positives:  {tp:,}")
    
    # Additional metrics
    specificity = tn / (tn + fp) if (tn + fp) > 0 else 0
    npv = tn / (tn + fn) if (tn + fn) > 0 else 0
    fpr = fp / (fp + tn) if (fp + tn) > 0 else 0
    fnr = fn / (fn + tp) if (fn + tp) > 0 else 0
    
    print(f"\n📊 Additional Metrics:")
    print(f"  Specificity: {specificity:.4f} ({specificity*100:.2f}%)")
    print(f"  NPV:         {npv:.4f} ({npv*100:.2f}%)")
    print(f"  FPR:         {fpr:.4f} ({fpr*100:.2f}%)")
    print(f"  FNR:         {fnr:.4f} ({fnr*100:.2f}%)")
    
    # Matthews Correlation Coefficient
    numerator = (tp * tn) - (fp * fn)
    denominator = np.sqrt((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn))
    mcc = numerator / denominator if denominator > 0 else 0
    print(f"  MCC:         {mcc:.4f}")
    
    return metrics, y_pred, y_pred_proba, cm

def plot_roc_curve(y_test, y_pred_proba, model_name: str, output_dir: str = "../reports/figures/"):
    """Plot ROC curve"""
    os.makedirs(output_dir, exist_ok=True)
    
    fpr, tpr, thresholds = roc_curve(y_test, y_pred_proba)
    roc_auc = roc_auc_score(y_test, y_pred_proba)
    
    plt.figure(figsize=(10, 8))
    plt.plot(fpr, tpr, color='darkorange', lw=2, label=f'ROC curve (AUC = {roc_auc:.4f})')
    plt.plot([0, 1], [0, 1], color='navy', lw=2, linestyle='--', label='Random Classifier')
    plt.xlim([0.0, 1.0])
    plt.ylim([0.0, 1.05])
    plt.xlabel('False Positive Rate', fontsize=12)
    plt.ylabel('True Positive Rate', fontsize=12)
    plt.title(f'ROC Curve - {model_name}', fontsize=14)
    plt.legend(loc="lower right", fontsize=10)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    
    output_path = f"{output_dir}/{model_name.lower()}_roc_curve.png"
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"✅ ROC curve saved to {output_path}")

def plot_precision_recall_curve(y_test, y_pred_proba, model_name: str, output_dir: str = "../reports/figures/"):
    """Plot Precision-Recall curve"""
    os.makedirs(output_dir, exist_ok=True)
    
    precision, recall, thresholds = precision_recall_curve(y_test, y_pred_proba)
    avg_precision = average_precision_score(y_test, y_pred_proba)
    
    plt.figure(figsize=(10, 8))
    plt.plot(recall, precision, color='blue', lw=2, label=f'PR curve (AP = {avg_precision:.4f})')
    plt.xlim([0.0, 1.0])
    plt.ylim([0.0, 1.05])
    plt.xlabel('Recall', fontsize=12)
    plt.ylabel('Precision', fontsize=12)
    plt.title(f'Precision-Recall Curve - {model_name}', fontsize=14)
    plt.legend(loc="lower left", fontsize=10)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    
    output_path = f"{output_dir}/{model_name.lower()}_pr_curve.png"
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"✅ Precision-Recall curve saved to {output_path}")

def plot_confusion_matrix(cm, model_name: str, output_dir: str = "../reports/figures/"):
    """Plot confusion matrix heatmap"""
    os.makedirs(output_dir, exist_ok=True)
    
    plt.figure(figsize=(8, 6))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                xticklabels=['Legitimate', 'Fraud'],
                yticklabels=['Legitimate', 'Fraud'])
    plt.xlabel('Predicted', fontsize=12)
    plt.ylabel('Actual', fontsize=12)
    plt.title(f'Confusion Matrix - {model_name}', fontsize=14)
    plt.tight_layout()
    
    output_path = f"{output_dir}/{model_name.lower()}_confusion_matrix.png"
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"✅ Confusion matrix saved to {output_path}")

def plot_feature_importance(model, feature_names, model_name: str, top_n: int = 20, output_dir: str = "../reports/figures/"):
    """Plot feature importance"""
    os.makedirs(output_dir, exist_ok=True)
    
    # Get feature importance
    if hasattr(model, 'feature_importances_'):
        importances = model.feature_importances_
    elif hasattr(model, 'coef_'):
        importances = np.abs(model.coef_[0])
    else:
        print("⚠️ Model does not have feature_importances_ attribute")
        return
    
    # Create DataFrame
    feature_importance_df = pd.DataFrame({
        'feature': feature_names[:len(importances)],
        'importance': importances
    }).sort_values('importance', ascending=False).head(top_n)
    
    # Plot
    plt.figure(figsize=(12, 8))
    plt.barh(feature_importance_df['feature'], feature_importance_df['importance'], color='steelblue')
    plt.xlabel('Importance', fontsize=12)
    plt.ylabel('Features', fontsize=12)
    plt.title(f'Top {top_n} Feature Importance - {model_name}', fontsize=14)
    plt.gca().invert_yaxis()
    plt.tight_layout()
    
    output_path = f"{output_dir}/{model_name.lower()}_feature_importance.png"
    plt.savefig(output_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"✅ Feature importance plot saved to {output_path}")
    
    return feature_importance_df

def find_optimal_threshold(y_test, y_pred_proba):
    """Find optimal threshold using Youden's J statistic"""
    fpr, tpr, thresholds = roc_curve(y_test, y_pred_proba)
    
    # Youden's J statistic
    j_scores = tpr - fpr
    optimal_idx = np.argmax(j_scores)
    optimal_threshold = thresholds[optimal_idx]
    
    # Also find threshold that maximizes F1 score
    precision, recall, thresholds_pr = precision_recall_curve(y_test, y_pred_proba)
    f1_scores = 2 * (precision[:-1] * recall[:-1]) / (precision[:-1] + recall[:-1] + 1e-10)
    optimal_f1_idx = np.argmax(f1_scores)
    optimal_f1_threshold = thresholds_pr[optimal_f1_idx] if len(thresholds_pr) > optimal_f1_idx else 0.5
    
    print(f"\n🎯 Optimal Threshold Analysis:")
    print(f"  Youden's J threshold: {optimal_threshold:.4f}")
    print(f"  Max F1 threshold:     {optimal_f1_threshold:.4f}")
    
    return optimal_threshold, optimal_f1_threshold

def save_evaluation_report(metrics, model_name: str, output_dir: str = "../reports/"):
    """Save evaluation metrics to JSON file"""
    os.makedirs(output_dir, exist_ok=True)
    
    report = {
        'model_name': model_name,
        'evaluation_timestamp': datetime.now().isoformat(),
        'metrics': metrics,
        'additional_info': {
            'evaluation_type': 'test_set',
            'scikit_learn_version': '1.3.2'
        }
    }
    
    output_path = f"{output_dir}/{model_name.lower()}_evaluation_report.json"
    with open(output_path, 'w') as f:
        json.dump(report, f, indent=2)
    
    print(f"✅ Evaluation report saved to {output_path}")

def compare_models(models_results: dict, output_dir: str = "../reports/"):
    """Compare multiple models"""
    os.makedirs(output_dir, exist_ok=True)
    
    # Create comparison DataFrame
    comparison_data = []
    for model_name, results in models_results.items():
        metrics = results['metrics']
        metrics['model'] = model_name
        comparison_data.append(metrics)
    
    comparison_df = pd.DataFrame(comparison_data)
    comparison_df = comparison_df.set_index('model')
    
    # Save comparison
    comparison_df.to_csv(f"{output_dir}/model_comparison.csv")
    
    # Plot comparison
    metrics_to_plot = ['accuracy', 'precision', 'recall', 'f1_score', 'roc_auc']
    
    fig, ax = plt.subplots(figsize=(12, 6))
    comparison_df[metrics_to_plot].plot(kind='bar', ax=ax)
    ax.set_title('Model Performance Comparison', fontsize=14)
    ax.set_xlabel('Model', fontsize=12)
    ax.set_ylabel('Score', fontsize=12)
    ax.set_ylim([0, 1])
    ax.legend(loc='lower right')
    ax.grid(True, alpha=0.3)
    plt.tight_layout()
    
    plt.savefig(f"{output_dir}/model_comparison.png", dpi=150, bbox_inches='tight')
    plt.close()
    
    print(f"✅ Model comparison saved to {output_dir}")
    print("\n📊 Model Comparison:")
    print(comparison_df[metrics_to_plot].round(4))
    
    return comparison_df

def main():
    parser = argparse.ArgumentParser(description="Evaluate fraud detection models")
    parser.add_argument("--xgboost-model", type=str, default="../models/xgboost_model.pkl", help="Path to XGBoost model")
    parser.add_argument("--lightgbm-model", type=str, default="../models/lightgbm_model.pkl", help="Path to LightGBM model")
    parser.add_argument("--data-dir", type=str, default="../data/processed/", help="Processed data directory")
    parser.add_argument("--output-dir", type=str, default="../reports/", help="Output directory for reports")
    parser.add_argument("--compare", action="store_true", help="Compare both models")
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("FRAUD DETECTION - MODEL EVALUATION")
    print("=" * 60)
    
    # Load test data
    X_test, y_test = load_test_data(args.data_dir)
    
    # Load feature names
    with open(f"{args.data_dir}/feature_names.txt", 'r') as f:
        feature_names = [line.strip() for line in f.readlines()]
    
    # Dictionary to store results
    models_results = {}
    
    # Evaluate XGBoost
    if os.path.exists(args.xgboost_model):
        xgb_model = load_model(args.xgboost_model)
        xgb_metrics, xgb_pred, xgb_proba, xgb_cm = evaluate_model(xgb_model, X_test, y_test, "XGBoost")
        
        # Generate plots
        plot_roc_curve(y_test, xgb_proba, "XGBoost", f"{args.output_dir}/figures/")
        plot_precision_recall_curve(y_test, xgb_proba, "XGBoost", f"{args.output_dir}/figures/")
        plot_confusion_matrix(xgb_cm, "XGBoost", f"{args.output_dir}/figures/")
        plot_feature_importance(xgb_model, feature_names, "XGBoost", output_dir=f"{args.output_dir}/figures/")
        
        # Find optimal threshold
        optimal_threshold, optimal_f1_threshold = find_optimal_threshold(y_test, xgb_proba)
        
        # Save report
        save_evaluation_report(xgb_metrics, "XGBoost", args.output_dir)
        
        models_results['XGBoost'] = {'metrics': xgb_metrics, 'model': xgb_model}
    else:
        print(f"⚠️ XGBoost model not found at {args.xgboost_model}")
    
    # Evaluate LightGBM
    if os.path.exists(args.lightgbm_model):
        lgb_model = load_model(args.lightgbm_model)
        lgb_metrics, lgb_pred, lgb_proba, lgb_cm = evaluate_model(lgb_model, X_test, y_test, "LightGBM")
        
        # Generate plots
        plot_roc_curve(y_test, lgb_proba, "LightGBM", f"{args.output_dir}/figures/")
        plot_precision_recall_curve(y_test, lgb_proba, "LightGBM", f"{args.output_dir}/figures/")
        plot_confusion_matrix(lgb_cm, "LightGBM", f"{args.output_dir}/figures/")
        plot_feature_importance(lgb_model, feature_names, "LightGBM", output_dir=f"{args.output_dir}/figures/")
        
        # Find optimal threshold
        optimal_threshold, optimal_f1_threshold = find_optimal_threshold(y_test, lgb_proba)
        
        # Save report
        save_evaluation_report(lgb_metrics, "LightGBM", args.output_dir)
        
        models_results['LightGBM'] = {'metrics': lgb_metrics, 'model': lgb_model}
    else:
        print(f"⚠️ LightGBM model not found at {args.lightgbm_model}")
    
    # Compare models
    if args.compare and len(models_results) > 1:
        compare_models(models_results, args.output_dir)
    
    print("\n" + "=" * 60)
    print("✅ EVALUATION COMPLETED SUCCESSFULLY!")
    print("=" * 60)

if __name__ == "__main__":
    main()