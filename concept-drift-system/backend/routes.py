import os
import pickle
import pandas as pd
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import desc
from pydantic import BaseModel

from database import get_db, StudentInteraction, DriftAlert

# Initialize Router
router = APIRouter()

# Schema for incoming data
class AnswerSubmission(BaseModel):
    student_id: str
    question_id: str
    correct: int
    time_taken: int
    retries: int
    topic: str

# Load ML Model Context
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, "data", "risk_model.pkl")

# We will load the model globally for the module
model = None
def get_model():
    global model
    if model is None:
        if os.path.exists(MODEL_PATH):
            with open(MODEL_PATH, "rb") as f:
                model = pickle.load(f)
        else:
            print(f"WARNING: Model not found at {MODEL_PATH}")
    return model

@router.post("/submit_answer")
def submit_answer(submission: AnswerSubmission, db: Session = Depends(get_db)):
    # 1. Save interaction to database
    new_interaction = StudentInteraction(
        student_id=submission.student_id,
        question_id=submission.question_id,
        correct=submission.correct,
        time_taken=submission.time_taken,
        retries=submission.retries,
        topic=submission.topic
    )
    db.add(new_interaction)
    db.commit()
    db.refresh(new_interaction)
    
    # 2. Fetch the last 10 interactions for that student
    recent_interactions = db.query(StudentInteraction).filter(
        StudentInteraction.student_id == submission.student_id
    ).order_by(desc(StudentInteraction.timestamp)).limit(10).all()
    
    # Reverse to keep chronological order
    recent_interactions = recent_interactions[::-1]
    
    if not recent_interactions:
         raise HTTPException(status_code=500, detail="Failed to retrieve saved interaction")
            
    # Convert to DataFrame
    df = pd.DataFrame([{
        'correct': i.correct,
        'time_taken': i.time_taken,
        'retries': i.retries,
    } for i in recent_interactions])
    
    # 3. Calculate features
    df['guess'] = ((df['time_taken'] < 6) & (df['correct'] == 0)).astype(int)
    
    # Calculate rolling metrics (representing the window)
    rolling_accuracy = df['correct'].mean()
    avg_time = df['time_taken'].mean()
    guess_rate = df['guess'].mean()
    retry_rate = df['retries'].mean()
    accuracy_drop = 1.0 - rolling_accuracy
    
    # Calculate time_norm 
    # To normalize properly, we typically need a min and max across all times, 
    # but here we use a bounded logic or typical normalization:
    epsilon = 1e-9
    inv_time = 1.0 / (avg_time + epsilon)
    # Using arbitrary reasonable bounds if we don't have the global max/min context here easily
    # A time of 1 second is inv_time 1.0. A time of 60 seconds is inv_time ~0.016
    min_inv = 0.016 # Assumed 60 seconds
    max_inv = 1.0   # Assumed 1 second execution
    time_norm = max(0.0, min(1.0, (inv_time - min_inv) / (max_inv - min_inv)))
    
    # Ensure all required features are present
    features = pd.DataFrame([{
        'rolling_accuracy': rolling_accuracy,
        'avg_time': avg_time,
        'guess_rate': guess_rate,
        'retry_rate': retry_rate,
        'accuracy_drop': accuracy_drop,
        'time_norm': time_norm
    }])
    
    # Drift Score Logic fallback for logging
    drift_score = 0.5 * accuracy_drop + 0.3 * guess_rate + 0.2 * time_norm
    drift_score = max(0.0, min(1.0, drift_score))
    
    risk_level = "NORMAL"
    if drift_score > 0.7:
        risk_level = "HIGH"
    elif drift_score > 0.4:
        risk_level = "MODERATE"
    
    alert_sent = False
    
    # 4. Load the trained model and predict risk probability
    clf = get_model()
    if clf is not None:
        # Assuming binary classifier
        probabilities = clf.predict_proba(features)[0]
        # typically index 1 is class 1 (at_risk)
        risk_probability = probabilities[1] if len(probabilities) > 1 else 0.0
        
        # 5. Save a DriftAlert if probability > 0.7
        if risk_probability > 0.7:
            alert = DriftAlert(
                student_id=submission.student_id,
                drift_score=drift_score,
                risk_level="HIGH" if risk_probability > 0.8 else "MODERATE", # Just mapped for alert
                reason=f"Model detected high probability of drift ({(risk_probability*100):.1f}%)"
            )
            db.add(alert)
            db.commit()
            alert_sent = True
            
    return {
        "drift_score": float(drift_score),
        "risk_level": risk_level,
        "alert_sent": alert_sent
    }

@router.get("/alerts")
def get_alerts(db: Session = Depends(get_db)):
    """Returns all unresolved drift alerts sorted by drift_score descending."""
    alerts = db.query(DriftAlert).filter(
        DriftAlert.is_resolved == 0
    ).order_by(desc(DriftAlert.drift_score)).all()
    
    return alerts

@router.get("/student/{student_id}/stats")
def get_student_stats(student_id: str, db: Session = Depends(get_db)):
    """Returns the last 30 interactions for a student."""
    interactions = db.query(StudentInteraction).filter(
        StudentInteraction.student_id == student_id
    ).order_by(desc(StudentInteraction.timestamp)).limit(30).all()
    
    return interactions
