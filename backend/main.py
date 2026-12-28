from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.database import create_db_and_tables
from backend import models
from backend.routes.places import router as places_router
from backend.routes.reports import router as reports_router
from backend.routes.business import router as business_router
from backend.routes.crowd import router as crowd_router
from backend.routes.auth import router as auth_router
from backend.routes.admin import router as admin_router

app = FastAPI(
    title="CROWDLESS API",
    description="Know Before You Go - Crowd Monitoring System",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(places_router)
app.include_router(reports_router)
app.include_router(business_router)
app.include_router(crowd_router)
app.include_router(auth_router)
app.include_router(admin_router)

@app.on_event("startup")
def on_startup():
    create_db_and_tables()


@app.get("/")
def home():
    return {
        "message": "Welcome to CROWDLESS!",
        "project": "Know Before You Go",
        "status": "Backend is running successfully"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "CROWDLESS"
    }