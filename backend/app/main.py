
from fastapi import FastAPI
from backend.app.routes import ml_routes

from app.database import engine, Base
import app.models

from app.routes import (
    auth,
    brands,
    influencers,
    applications,
    collaborations,
    reviews,
    verification,
    notifications,
    payments,
    admin
)


# 1. Create FastAPI Application

app = FastAPI(
    title="CollabConnect API",
    description="Influencer and Brand Collaboration Platform",
    version="1.0.0"
)

app.include_router(ml_routes.router)

# 2. Create Database Tables

Base.metadata.create_all(bind=engine)


# 3. Register API Routers

app.include_router(auth.router)
app.include_router(brands.router)
app.include_router(influencers.router)
app.include_router(applications.router)
app.include_router(collaborations.router)
app.include_router(reviews.router)
app.include_router(verification.router)
app.include_router(notifications.router)
app.include_router(payments.router)
app.include_router(admin.router)


# 4. Home Route

@app.get("/")
def home():

    return {
        "message": "Welcome to CollabConnect API",
        "status": "Running"
    }


# 5. Health Check

@app.get("/health")
def health_check():

    return {
        "status": "healthy"
    }
