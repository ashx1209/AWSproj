import os
import argparse
import pandas as pd
import xgboost as xgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score, classification_report

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--n_estimators', type=int, default=300)
    parser.add_argument('--max_depth', type=int, default=6)
    parser.add_argument('--learning_rate', type=float, default=0.05)
    
    args = parser.parse_args()
    
    input_dir = os.environ.get('SM_CHANNEL_TRAIN', '/opt/ml/input/data/train')
    model_dir = os.environ.get('SM_MODEL_DIR', '/opt/ml/model')
    
    print("Loading engineered dataset inside AWS container...")
    files = [os.path.join(input_dir, f) for f in os.listdir(input_dir) if f.endswith('.parquet')]
    data_path = files[0] if files else input_dir
    
    df = pd.read_parquet(data_path)
    print(f"Dataset shape: {df.shape}")
    
    for col in df.select_dtypes(include=['float64']).columns:
        df[col] = df[col].astype('float32')
    for col in df.select_dtypes(include=['int64']).columns:
        df[col] = df[col].astype('int32')
        
    target_col = 'target' if 'target' in df.columns else df.columns[-1]
    X = df.drop(columns=[target_col])
    y = df[target_col]
    
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )
    
    neg_count, pos_count = (y_train == 0).sum(), (y_train == 1).sum()
    scale_weight = neg_count / pos_count if pos_count > 0 else 1.0
    
    print("Training XGBoost Classifier...")
    model = xgb.XGBClassifier(
        n_estimators=args.n_estimators,
        max_depth=args.max_depth,
        learning_rate=args.learning_rate,
        scale_pos_weight=scale_weight,
        tree_method='hist',
        enable_categorical=True,
        random_state=42
    )
    
    model.fit(X_train, y_train)
    
    # Generate Probabilities & Predictions
    y_proba = model.predict_proba(X_test)[:, 1]
    y_pred = (y_proba >= 0.5).astype(int)
    
    # Print Full Evaluation Metrics to AWS Logs
    print("\n" + "="*50)
    print(f"Validation ROC-AUC: {roc_auc_score(y_test, y_proba):.4f}")
    print("="*50)
    print("\nCLASSIFICATION REPORT:")
    print(classification_report(y_test, y_pred, target_names=["Non-Default (0)", "Default (1)"]))
    print("="*50 + "\n")
    
    output_path = os.path.join(model_dir, "xgboost_model.bin")
    model.save_model(output_path)
    print(f"Model saved to {output_path}")