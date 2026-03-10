import pandas as pd
import numpy as np
import os
import pickle

try:
    from sklearn.model_selection import train_test_split
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.metrics import accuracy_score, classification_report
except ImportError:
    print("Warning: 'scikit-learn' not found. Please install via 'pip install scikit-learn'")
    import sys
    sys.exit(1)

def main():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    input_path = os.path.join(base_dir, 'data', 'drift_scores.csv')
    model_path = os.path.join(base_dir, 'data', 'risk_model.pkl')
    
    print(f"Loading data from {input_path}")
    df = pd.read_csv(input_path)
    
    # In drift_score.py, time_norm wasn't explicitly saved as a column, so we recreate it if missing
    if 'time_norm' not in df.columns:
        epsilon = 1e-9
        inv_time = 1.0 / (df['avg_time'] + epsilon)
        min_inv = inv_time.min()
        max_inv = inv_time.max()
        if max_inv > min_inv:
            df['time_norm'] = (inv_time - min_inv) / (max_inv - min_inv)
        else:
            df['time_norm'] = 0.0
            
    # Drop rows with missing values
    initial_len = len(df)
    df = df.dropna()
    dropped = initial_len - len(df)
    if dropped > 0:
        print(f"Dropped {dropped} rows with missing values.")
        
    # Create a binary label 'at_risk' where 1 means drift_score > 0.6
    df['at_risk'] = (df['drift_score'] > 0.6).astype(int)
    print(f"Distribution of 'at_risk':\n{df['at_risk'].value_counts()}")
    
    # Use specified features
    features = ['rolling_accuracy', 'avg_time', 'guess_rate', 'retry_rate', 'accuracy_drop', 'time_norm']
    
    X = df[features]
    y = df['at_risk']
    
    # Split data 80/20 for training and testing
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    print("\nTraining RandomForestClassifier with 100 estimators...")
    clf = RandomForestClassifier(n_estimators=100, random_state=42)
    clf.fit(X_train, y_train)
    
    y_pred = clf.predict(X_test)
    
    # Evaluation
    acc = accuracy_score(y_test, y_pred)
    print(f"\nModel Accuracy: {acc:.4f}")
    
    print("\nClassification Report (Precision and Recall):")
    print(classification_report(y_test, y_pred))
    
    print("Feature Importances (Ranked):")
    importances = clf.feature_importances_
    indices = np.argsort(importances)[::-1]
    
    for rank, idx in enumerate(indices, 1):
        print(f"{rank}. {features[idx]}: {importances[idx]:.4f}")
        
    # Save the trained model
    with open(model_path, 'wb') as f:
        pickle.dump(clf, f)
        
    print(f"\nSaved trained model to {model_path}")

if __name__ == "__main__":
    main()
