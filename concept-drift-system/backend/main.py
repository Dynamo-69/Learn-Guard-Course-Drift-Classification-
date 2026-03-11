import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from routes import router
from database import create_tables

# Create tables in the DB on startup
create_tables()

app = FastAPI(
    title="LearnGuard AI API",
    description="Backend API for tracking student interactions and detecting concept drift",
    version="1.0.0"
)

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include the endpoints defined in routes.py
# If you don't want /api prefix you can remove it. I'll include it simply with no prefix based on typical request or keep /api.
# Let's mount the routes directly or add prefix if wanted.
app.include_router(router)

# Serve the frontend static files with absolute path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(os.path.dirname(BASE_DIR), "frontend")
app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")

@app.get("/")
def read_root():
    return {"status": "ok", "message": "LearnGuard AI API is running"}
