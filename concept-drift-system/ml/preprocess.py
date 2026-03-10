import pandas as pd
import os

def main():
    # Define file paths relative to script location
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    
    input_file = os.path.join(project_root, 'data', 'student_behavior_dataset.csv')
    output_file = os.path.join(project_root, 'data', 'clean_data.csv')
    
    print(f"Loading data from {input_file}...")
    try:
        df = pd.read_csv(input_file)
    except FileNotFoundError:
        print(f"Error: Could not find {input_file}")
        return
        
    print(f"Row count before preprocessing: {len(df)}")
    
    # 1. Convert the timestamp column to proper datetime format
    if 'timestamp' in df.columns:
        df['timestamp'] = pd.to_datetime(df['timestamp'])
    else:
        print("Warning: 'timestamp' column not found.")
        
    # 2. Sort the data by student_id and timestamp
    sort_cols = [c for c in ['student_id', 'timestamp'] if c in df.columns]
    if sort_cols:
        df = df.sort_values(by=sort_cols)
        
    # 3. Fill any missing time_taken values with the column average
    if 'time_taken' in df.columns:
        df['time_taken'] = df['time_taken'].fillna(df['time_taken'].mean())
    else:
        print("Warning: 'time_taken' column not found.")
        
    # 4. Fill missing retries with 0
    if 'retries' in df.columns:
        df['retries'] = df['retries'].fillna(0)
    else:
        print("Warning: 'retries' column not found.")
        
    # 5. Convert the correct column to integer type
    if 'correct' in df.columns:
        # Fill any missing values before casting to int
        df['correct'] = df['correct'].fillna(0).astype(int)
    else:
        print("Warning: 'correct' column not found.")
        
    # 6. Remove duplicate rows
    df = df.drop_duplicates()
    
    print(f"Row count after preprocessing: {len(df)}")
    
    # Save the result
    print(f"Saving cleaned data to {output_file}...")
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    df.to_csv(output_file, index=False)
    print("Cleaning complete!")

if __name__ == "__main__":
    main()
