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
    output_path = os.path.join(base_dir, 'data', 'advanced_drift_events.csv')
    
    print(f"Loading data from {input_path}")
    df = pd.read_csv(input_path)
    
    if 'timestamp' in df.columns:
        df = df.sort_values(by=['student_id', 'timestamp'])
    else:
        df = df.sort_values(by=['student_id'])
        
    drift_events = []
    
    for student_id, student_data in df.groupby('student_id'):
        adwin = drift.ADWIN()
        ddm = drift.binary.DDM()
        ph = drift.PageHinkley()
        
        for _, row in student_data.iterrows():
            accuracy = row['rolling_accuracy']
            timestamp = row.get('timestamp', None)
            guess_rate = row['guess_rate']
            
            adwin.update(accuracy)
            ddm.update(accuracy)
            ph.update(accuracy)
            
            def is_drifted(detector):
                # Backwards compatible check for different river versions
                return getattr(detector, 'change_detected', False) or getattr(detector, 'drift_detected', False)
                
            adwin_drift = is_drifted(adwin)
            ddm_drift = is_drifted(ddm)
            ph_drift = is_drifted(ph)
            
            triggered_detectors = []
            if adwin_drift: triggered_detectors.append("ADWIN")
            if ddm_drift: triggered_detectors.append("DDM")
            if ph_drift: triggered_detectors.append("PageHinkley")
            
            if len(triggered_detectors) > 0:
                num_triggered = len(triggered_detectors)
                confidence_score = num_triggered / 3.0
                high_confidence = num_triggered >= 2
                
                drift_events.append({
                    'student_id': student_id,
                    'timestamp': timestamp,
                    'accuracy': accuracy,
                    'guess_rate': guess_rate,
                    'triggered_detectors': ", ".join(triggered_detectors),
                    'confidence_score': confidence_score,
                    'high_confidence': high_confidence
                })
                
    events_df = pd.DataFrame(drift_events)
    
    if not events_df.empty:
        total_events = len(events_df)
        high_conf_events = events_df['high_confidence'].sum()
        events_df.to_csv(output_path, index=False)
    else:
        total_events = 0
        high_conf_events = 0
        pd.DataFrame(columns=[
            'student_id', 'timestamp', 'accuracy', 'guess_rate', 
            'triggered_detectors', 'confidence_score', 'high_confidence'
        ]).to_csv(output_path, index=False)
        
    print("\n--- Advanced Drift Detection Summary ---")
    print(f"Total drift events detected: {total_events}")
    print(f"High confidence events (>=2 detectors): {high_conf_events}")
    print(f"Saved events to {output_path}")

if __name__ == "__main__":
    main()
