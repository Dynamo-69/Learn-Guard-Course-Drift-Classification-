import pandas as pd
import os

def generate_explanation(student_id, student_data):
    # Get the most recent row for overall score and risk
    latest_row = student_data.iloc[-1]
    drift_score = latest_row['drift_score']
    risk_level = latest_row['risk_level']
    
    # Get metrics from the latest row (representing the rolling window of the last 10 rows)
    rolling_accuracy = latest_row['rolling_accuracy']
    guess_rate = latest_row['guess_rate']
    avg_time = latest_row['avg_time']
    retry_rate = latest_row['retry_rate']
    
    reasons = []
    
    if rolling_accuracy < 0.5:
        reasons.append(f"accuracy has dropped significantly (currently at {rolling_accuracy*100:.1f}%)")
    if guess_rate > 0.4:
        reasons.append(f"they are exhibiting high guessing behavior (guess rate: {guess_rate*100:.1f}%)")
    if avg_time < 10:
        reasons.append(f"they are answering questions too fast (average time: {avg_time:.1f} seconds)")
    if retry_rate > 0.3:
        reasons.append(f"they seem confused and are relying on retries (retry rate: {retry_rate*100:.1f}%)")
        
    explanation = (
        f"Student {student_id} is currently at {risk_level} risk with a drift score of {drift_score:.2f}.\n"
        f"This alert was triggered because "
    )
    
    if reasons:
        explanation += " and ".join(reasons) + ".\n"
    else:
        explanation += "their overall performance metrics have degraded.\n"
        
    # Analyze weakest topics in the last 10 rows
    latest_10 = student_data.tail(10)
    
    weakest_topics_str = "Unknown"
    if 'topic' in latest_10.columns and 'correct' in latest_10.columns:
        topic_errors = latest_10[latest_10['correct'] == 0].groupby('topic').size().sort_values(ascending=False)
        top_3_weakest = topic_errors.head(3).index.tolist()
        if top_3_weakest:
            weakest_topics_str = ", ".join(top_3_weakest)
            explanation += f"In their most recent attempts, their weakest topics were: {weakest_topics_str}.\n"
        else:
            explanation += "They did not have any explicit incorrect answers in the recorded topics recently.\n"
    else:
         explanation += "Topic tracking is not available in the current dataset.\n"
         
    explanation += "Recommendation: Review the weakest topics and perhaps offer a more engaging format to prevent rapid guessing."
    
    return explanation, drift_score

def main():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    input_path = os.path.join(base_dir, 'data', 'drift_scores.csv')
    
    print(f"Loading data from {input_path}")
    df = pd.read_csv(input_path)
    
    if 'timestamp' in df.columns:
        df = df.sort_values(by=['student_id', 'timestamp'])
    else:
        df = df.sort_values(by=['student_id'])
        
    explanations = []
    
    for student_id, student_data in df.groupby('student_id'):
        # Check if the student's latest risk level is HIGH
        latest_risk = student_data.iloc[-1]['risk_level']
        if latest_risk == 'HIGH':
            explanation_text, score = generate_explanation(student_id, student_data)
            explanations.append({
                'student_id': student_id,
                'drift_score': score,
                'explanation': explanation_text
            })
            
    # Sort by drift score descending
    explanations = sorted(explanations, key=lambda x: x['drift_score'], reverse=True)
    
    print("\n" + "="*80)
    print("TOP 5 HIGHEST RISK STUDENTS EXPLANATION REPORT")
    print("="*80 + "\n")
    
    for i, exp in enumerate(explanations[:5]):
        print(f"--- Rank {i+1} ---")
        print(exp['explanation'])
        print("\n" + "-"*40 + "\n")

if __name__ == "__main__":
    main()
