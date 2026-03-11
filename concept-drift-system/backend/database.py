import os
from datetime import datetime
from dotenv import load_dotenv
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime
# SQLAlchemy 2.0 style imports
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import sessionmaker

# Load environment variables from .env file
load_dotenv()

# Get the database URL from the environment
DATABASE_URL = os.getenv("DATABASE_URL")

# Fallback to local SQLite for development if no DATABASE_URL is provided
if not DATABASE_URL:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    DATA_DIR = os.path.join(os.path.dirname(BASE_DIR), "data")
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
    SQLITE_PATH = os.path.join(DATA_DIR, "concept_drift.db")
    DATABASE_URL = f"sqlite:///{SQLITE_PATH}"
    print(f"Using local SQLite database at: {SQLITE_PATH}")

# Create SQLAlchemy engine
# Note: check_same_thread=False is needed for SQLite when used with FastAPI
if DATABASE_URL.startswith("sqlite"):
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
else:
    engine = create_engine(DATABASE_URL)

# Create SessionLocal class
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create a Base class
Base = declarative_base()

# --- Modals ---

class StudentInteraction(Base):
    __tablename__ = "student_interactions"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(String, index=True, nullable=False)
    question_id = Column(String, nullable=False)
    correct = Column(Integer, nullable=False) # 1 for correct, 0 for incorrect
    time_taken = Column(Integer, nullable=False)
    retries = Column(Integer, nullable=False)
    topic = Column(String, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)

class DriftAlert(Base):
    __tablename__ = "drift_alerts"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(String, index=True, nullable=False)
    drift_score = Column(Float, nullable=False)
    risk_level = Column(String, nullable=False) # HIGH, MODERATE, NORMAL
    reason = Column(String, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    is_resolved = Column(Integer, default=0, nullable=False) # 0 for no, 1 for yes

# --- Functions ---

def create_tables():
    """Create all tables in the database."""
    print(f"Creating database tables in {DATABASE_URL} ...")
    try:
        Base.metadata.create_all(bind=engine)
        print("Tables created successfully.")
    except Exception as e:
        print(f"Error creating tables: {e}")

def get_db():
    """
    Generator function for FastAPI dependency injection.
    Creates a new database session per request and closes it after the request.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

if __name__ == "__main__":
    create_tables()
