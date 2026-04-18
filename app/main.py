"""
Resume Screening Application - Main Entry Point
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import auth, candidate, recruiter, resume

app = FastAPI(
    title="Resume Screening API",
    description="API for resume screening and candidate matching",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/v1")
app.include_router(candidate.router, prefix="/api/v1")
app.include_router(recruiter.router, prefix="/api/v1")
app.include_router(resume.router, prefix="/api/v1")

@app.get("/")
async def root():
    return {"message": "Resume Screening API is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
