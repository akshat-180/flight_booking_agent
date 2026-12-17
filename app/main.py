
from fastapi import FastAPI

from app.routes.flight_routes import router as flight_router

app = FastAPI(
    title="AI Flight Booking Agent",
    description="Flight search backend using Duffel API",
    version="1.0.0"
)

app.include_router(flight_router)


@app.get("/")
def home():
    return {
        "message": "Flight Booking API is running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }
