import os
from celery import Celery
from river.drift import ADWIN
from sqlalchemy.orm import Session
from database import SessionLocal, StudentInteraction, DriftAlert

# Initialize Celery
# Local fallback to localhost redis if no environment variable is set
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
CELERY_BROKER_URL = REDIS_URL
CELERY_RESULT_BACKEND = REDIS_URL

print(f"Connecting Celery to Redis at: {REDIS_URL}")

celery_app = Celery("tasks", broker=CELERY_BROKER_URL, backend=CELERY_RESULT_BACKEND)

@celery_app.task
def analyze_drift(student_id: str, topic: str):
    """
    Perform deep drift analysis in the background.
    This aligns with Phase 03 of the Build Phases.
    """
    db = SessionLocal()
    try:
        # 1. Fetch interaction history
        interactions = db.query(StudentInteraction).filter(
            StudentInteraction.student_id == student_id,
            StudentInteraction.topic == topic
        ).order_by(StudentInteraction.timestamp).all()

        if not interactions:
            return "No interactions found"

        # 2. ADWIN Processing
        adwin = ADWIN()
        drift_detected = False
        
        for interaction in interactions:
            adwin.update(float(interaction.correct))
            if adwin.drift_detected:
                drift_detected = True

        # 3. Decision Logic
        drift_score = 1.0 - adwin.estimation
        
        if drift_detected:
            # Persistent alert if drift is statistically significant
            alert = DriftAlert(
                student_id=student_id,
                drift_score=drift_score,
                risk_level="ALERT",
                reason=f"Asynchronous analysis confirmed significant drift in topic: {topic}"
            )
            db.add(alert)
            db.commit()
            return f"Drift detected for {student_id} in {topic}"

        return f"Analysis complete for {student_id}, no new drift detected"
    finally:
        db.close()
