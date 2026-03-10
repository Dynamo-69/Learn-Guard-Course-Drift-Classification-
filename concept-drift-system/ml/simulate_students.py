import csv
import random
import os
from datetime import datetime, timedelta

def generate_student_data():
    random.seed(42)
    
    num_students = 50
    topics = ['Arrays', 'Graphs', 'DP', 'Sorting', 'Trees']
    
    records = []
    start_time = datetime(2023, 9, 1, 8, 0, 0)
    
    # 50 questions per phase
    phases = [
        (0.50, 30, 60, 50),
        (0.75, 20, 40, 50),
        (0.90, 15, 30, 50),
        (0.35, 2, 8, 50)
    ]
    
    for student_id in range(1, num_students + 1):
        current_time = start_time + timedelta(days=random.randint(0, 10))
        
        for phase_idx, (accuracy, min_time, max_time, num_questions) in enumerate(phases, 1):
            for _ in range(num_questions):
                topic = random.choice(topics)
                question_id = f"{topic[:3].upper()}_{random.randint(100, 999)}"
                correct = 1 if random.random() < accuracy else 0
                time_taken = round(random.uniform(min_time, max_time), 2)
                retries = random.randint(0, 3) if not correct else 0
                
                records.append({
                    'student_id': student_id,
                    'question_id': question_id,
                    'correct': correct,
                    'time_taken': time_taken,
                    'retries': retries,
                    'topic': topic,
                    'timestamp': current_time.strftime('%Y-%m-%d %H:%M:%S')
                })
                
                current_time += timedelta(minutes=random.randint(1, 10))

    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(base_dir, 'data')
    os.makedirs(data_dir, exist_ok=True)
    out_path = os.path.join(data_dir, 'student_behavior_dataset.csv')
    
    keys = ['student_id', 'question_id', 'correct', 'time_taken', 'retries', 'topic', 'timestamp']
    with open(out_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        writer.writerows(records)
        
    print(f"Generated {len(records)} records for {num_students} students.")
    print(f"Dataset saved to {os.path.abspath(out_path)}")
    print("\nSample records:")
    for i, record in enumerate(records[:5]):
        print(record)

if __name__ == "__main__":
    generate_student_data()
