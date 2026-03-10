import pandas as pd
import numpy as pd_np
import os

def main():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    input_path = os.path.join(base_dir, 'data', 'features.csv')
    scores_path = os.path.join(base_dir, 'data', 'drift_scores.csv')
    summary_path = os.path.join(base_dir, 'data', 'student_risk_summary.csv')
    
    print(f"Loading data from {input_path}")
    df = pd.read_csv(input_path)
    
    # Check if avg_time contains 0s to avoid division by zero
    # We add a small epsilon
    epsilon = 1e-9
    inv_time = 1.0 / (df['avg_time'] + epsilon)
    
    # Normalize inverse time (0 to 1 range linearly scaling from min to max)
    min_inv = inv_time.min()
    max_inv = inv_time.max()
    
    if max_inv > min_inv:
        normalized_time = (inv_time - min_inv) / (max_inv - min_inv)
    else:
        normalized_time = 0.0 # fallback if all times are the same
        
    # Calculate drift score
    df['drift_score'] = (
        0.5 * df['accuracy_drop'] + 
        0.3 * df['guess_rate'] + 
        0.2 * normalized_time
    )
    
    # Clip between 0 and 1
    df['drift_score'] = df['drift_score'].clip(lower=0, upper=1)
    
    # Add risk level
    # pd.cut could also be used here
    def get_risk(score):
        if score > 0.7:
            return 'HIGH'
        elif score > 0.4:
            return 'MODERATE'
        else:
            return 'NORMAL'
            
    df['risk_level'] = df['drift_score'].apply(get_risk)
    
    print(f"Saving full scores to {scores_path}")
    df.to_csv(scores_path, index=False)
    
    # Create student summary table with each student's most recent drift_score and risk_level
    # To get most recent, we assume data is either sorted by time naturally or we can sort it.
    if 'timestamp' in df.columns:
        df = df.sort_values(by=['student_id', 'timestamp'])
    else:
        # Assuming original order or question_id implies time order
        # Ensure it's sorted by student_id
        df = df.sort_values(by=['student_id']) # In pandas, typical subsequent operations on index keep relative order
    
    # Groupby student_id and take the last row
    summary_df = df.groupby('student_id').last().reset_index()
    summary_df = summary_df[['student_id', 'drift_score', 'risk_level']]
    
    # Sort by drift_score descending
    summary_df = summary_df.sort_values(by='drift_score', ascending=False)
    
    print(f"Saving student risk summary to {summary_path}")
    summary_df.to_csv(summary_path, index=False)
    
    print("\n--- Top 10 Highest Risk Students ---")
    print(summary_df.head(10).to_string(index=False))

if __name__ == "__main__":
    main()
