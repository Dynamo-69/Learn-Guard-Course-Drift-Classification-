import os
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import desc
from pydantic import BaseModel
from river.drift import ADWIN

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
    
    # 2. Fetch the entire interaction history for that topic and student to feed into ADWIN
    interactions = db.query(StudentInteraction).filter(
        StudentInteraction.student_id == submission.student_id,
        StudentInteraction.topic == submission.topic
    ).order_by(StudentInteraction.timestamp).all()
        
    # 3. Initialize ADWIN drift detector
    # ADWIN operates on a stream of data. We pass the binary correct/incorrect stream.
    adwin = ADWIN()
    
    drift_detected = False
    drift_point = None
    
    # Push history through the stream
    for i, interaction in enumerate(interactions):
        # We process binary correct answers
        val = float(interaction.correct)
        adwin.update(val)
        
        if adwin.drift_detected:
            # Reached a point where the mean of the sub-windows shifted significantly
            drift_detected = True
            drift_point = i
            # Once detected, ADWIN resets its internal window automatically

    # 4. Use ADWIN's internal estimation (mean of current window) for the Drift Score
    # adwin.estimation represents the current accuracy (0.0 to 1.0)
    # Drift Score = 1.0 - accuracy (proportion of recent errors)
    current_accuracy = adwin.estimation
    drift_score = 1.0 - current_accuracy
    
    # Optional enhancement: incorporate variance for "stability" confidence
    # But accuracy drop is the most direct indicator for the user
    drift_score = min(1.0, max(0.0, float(drift_score)))

    risk_level = "SAFE"
    if drift_score > 0.6 or drift_detected:
        risk_level = "ALERT"
    elif drift_score > 0.3:
        risk_level = "MONITOR"
    
    alert_sent = False
    
    # 4. Save a DriftAlert if ADWIN explicitly detected a drift
    # Only triggered at the exact moment the stream shifts significantly
    if drift_detected and drift_point == len(interactions) - 1:
        alert = DriftAlert(
            student_id=submission.student_id,
            drift_score=drift_score,
            risk_level="ALERT", 
            reason=f"ADWIN detected a significant performance drift in topic: {submission.topic}"
        )
        db.add(alert)
        db.commit()
        alert_sent = True
            
    # 5. Trigger background analysis (Celery) for deeper inspection
    try:
        from worker import analyze_drift
        analyze_drift.delay(submission.student_id, submission.topic)
    except Exception as e:
        print(f"Failed to queue background task: {e}")

    return {
        "drift_score": float(drift_score),
        "risk_level": risk_level,
        "alert_sent": alert_sent,
        "adwin_detected_now": drift_detected and drift_point == len(interactions) - 1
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

@router.get("/students")
def get_students(db: Session = Depends(get_db)):
    """Returns a list of unique student IDs who have interactions."""
    students = db.query(StudentInteraction.student_id).distinct().all()
    return [s[0] for s in students]
