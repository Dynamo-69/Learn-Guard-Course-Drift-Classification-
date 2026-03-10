from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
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
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include the endpoints defined in routes.py
# If you don't want /api prefix you can remove it. I'll include it simply with no prefix based on typical request or keep /api.
# Let's mount the routes directly or add prefix if wanted.
app.include_router(router)

@app.get("/")
def read_root():
    return {"status": "ok", "message": "LearnGuard AI API is running"}
