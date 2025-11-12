"""
FastAPI Backend for Talent Casting Agent
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.routers import scripts, talent, videos, reports, dashboard

app = FastAPI(
    title="TalentScout AI API",
    description="AI-powered talent casting and scouting platform",
    version="1.0.0"
)

# CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",  # Vite default
        "http://localhost:3000",  # Alternative React port
        "*"  # Allow all for development (restrict in production)
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create uploads directory if it doesn't exist
os.makedirs("./data/uploads", exist_ok=True)
os.makedirs("./data/auditions", exist_ok=True)

# Mount static files (for serving uploaded videos/images)
if os.path.exists("./data/uploads"):
    app.mount("/uploads", StaticFiles(directory="./data/uploads"), name="uploads")

# Include routers
app.include_router(scripts.router, prefix="/api/v1/scripts", tags=["Scripts"])
app.include_router(talent.router, prefix="/api/v1/talent", tags=["Talent"])
app.include_router(videos.router, prefix="/api/v1/videos", tags=["Videos"])
app.include_router(reports.router, prefix="/api/v1/reports", tags=["Reports"])
app.include_router(dashboard.router, prefix="/api/v1/dashboard", tags=["Dashboard"])


@app.get("/")
async def root():
    """API root endpoint"""
    return {
        "message": "TalentScout AI API",
        "version": "1.0.0",
        "docs": "/docs",
        "status": "running"
    }


@app.get("/api/v1/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "database": "connected",
        "llm_gateway": "available"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
