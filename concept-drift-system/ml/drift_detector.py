import pandas as pd
import os

try:
    from river import drift
except ImportError:
    print("Warning: 'river' not found. Please install via 'pip install river'")
    import sys
    sys.exit(1)

def main():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    input_path = os.path.join(base_dir, 'data', 'features.csv')
    output_path = os.path.join(base_dir, 'data', 'drift_events.csv')
    
    print(f"Loading data from {input_path}")
    df = pd.read_csv(input_path)
    
    # Ideally, if 'timestamp' is available, we would sort by student_id and timestamp.
    # We will sort by student_id to ensure grouping works as expected.
    if 'timestamp' in df.columns:
        df = df.sort_values(by=['student_id', 'timestamp'])
    
    drift_events = []
    
    for student_id, student_data in df.groupby('student_id'):
        # For each student, create a fresh ADWIN detector
        detector = drift.ADWIN()
        
        # Feed accuracy values one by one using detector.update()
        for _, row in student_data.iterrows():
            accuracy = row['rolling_accuracy']
            guess_rate = row['guess_rate']
            
            # The river API for drift detection might differ slightly across versions. 
            # In latest versions, returning a tuple or the detector itself may be checked via 'change_detected'
            # Note: river drift detectors take floats as input.
            # Depending on version: detector.update(val)
            # detector.drift_detected / change_detected
            
            # River version 0.21.2 usage:
            detector.update(accuracy)
            
            # Check for drift using the typically supported property
            # For ADWIN, the property is often 'drift_detected' in recent versions.
            # Using hasattr to support differences, as prompt explicitly requested 'change_detected'.
            # River 0.21 changed it to `drift_detected`. Let's try `change_detected` first then fallback.
            drift_occurred = getattr(detector, 'change_detected', False)
            if not getattr(detector, 'change_detected', False) and hasattr(detector, 'drift_detected'):
                drift_occurred = detector.drift_detected
                
            if drift_occurred:
                print(f"Alert: Drift detected! Student ID: {student_id}, Accuracy: {accuracy:.4f}, Guess Rate: {guess_rate:.4f}")
                drift_events.append({
                    'student_id': student_id,
                    'drift_accuracy': accuracy,
                    'guess_rate': guess_rate
                })
                # We do not explicitly reset as ADWIN reset happens inherently or user didn't ask 
                # (some libraries do it on the fly and 'change_detected' is true for that one step)
                
    total_events = len(drift_events)
    unique_students = len(set(e['student_id'] for e in drift_events))
    
    print("\n--- Drift Detection Summary ---")
    print(f"Total number of drift events detected: {total_events}")
    print(f"Unique students affected: {unique_students}")
    
    events_df = pd.DataFrame(drift_events)
    
    # Check if there are events before trying to save a fully empty dataframe, although an empty df with columns is fine too
    if not events_df.empty:
        events_df.to_csv(output_path, index=False)
    else:
        # Create empty CSV with right columns
        pd.DataFrame(columns=['student_id', 'drift_accuracy', 'guess_rate']).to_csv(output_path, index=False)
        
    print(f"Saved drift events to {output_path}")

if __name__ == "__main__":
    main()
