import pandas as pd
import os

def main():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    input_path = os.path.join(base_dir, 'data', 'clean_data.csv')
    output_path = os.path.join(base_dir, 'data', 'features.csv')
    
    print(f"Loading data from {input_path}")
    df = pd.read_csv(input_path)
    
    # Guess flag: 1 if time_taken < 6 AND correct == 0, else 0
    df['guess'] = ((df['time_taken'] < 6) & (df['correct'] == 0)).astype(int)
    
    # Use groupby + transform with rolling
    def rolling_mean(x):
        return x.rolling(window=10, min_periods=1).mean()
        
    df['rolling_accuracy'] = df.groupby('student_id')['correct'].transform(rolling_mean)
    df['avg_time'] = df.groupby('student_id')['time_taken'].transform(rolling_mean)
    
    # Time Variance: rolling standard deviation of time_taken
    def rolling_std(x):
        return x.rolling(window=10, min_periods=1).std()
    df['time_variance'] = df.groupby('student_id')['time_taken'].transform(rolling_std).fillna(0)
    
    # Topic Error Clustering: rolling sum of errors (correct=0) per topic per student
    df['error'] = (df['correct'] == 0).astype(int)
    def rolling_sum(x):
        return x.rolling(window=5, min_periods=1).sum()
    df['topic_error_cluster'] = df.groupby(['student_id', 'topic'])['error'].transform(rolling_sum)
    
    df['guess_rate'] = df.groupby('student_id')['guess'].transform(rolling_mean)
    df['retry_rate'] = df.groupby('student_id')['retries'].transform(rolling_mean)
    
    # Accuracy drop
    df['accuracy_drop'] = 1 - df['rolling_accuracy']
    
    print(f"Saving engineered features to {output_path}")
    df.to_csv(output_path, index=False)
    
    print("\nSummary Statistics of new columns:")
    cols = ['rolling_accuracy', 'avg_time', 'time_variance', 'topic_error_cluster', 'guess', 'guess_rate', 'retry_rate', 'accuracy_drop']
    print(df[cols].describe())

if __name__ == "__main__":
    main()
