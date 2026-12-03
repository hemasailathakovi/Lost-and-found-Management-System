from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import app.infrastructure.database.models
from app.infrastructure.database.database import engine, Base
from app.presentation.routes.auth_routes import router as auth_router
from app.presentation.routes.item_routes import router as item_router
from app.presentation.routes.match_routes import router as match_router
from app.presentation.routes.claim_routes import router as claim_router
from app.presentation.routes.admin_routes import router as admin_router
from app.presentation.routes.notification_routes import router as notification_router

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Findora - Lost & Found Portal",
    description="AI-powered lost and found portal with image matching using CLIP",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth_router)
app.include_router(item_router)
app.include_router(match_router)
app.include_router(claim_router)
app.include_router(admin_router)
app.include_router(notification_router)


import os
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

# Static files and frontend mounts
os.makedirs("uploads", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

if os.path.exists("frontend"):
    app.mount("/frontend", StaticFiles(directory="frontend", html=True), name="frontend")


@app.get("/")
def root():
    if os.path.exists("frontend/index.html"):
        return FileResponse("frontend/index.html")
    return {
        "message": "Welcome to Findora - Lost & Found Portal",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
