from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database.database import engine, Base, SessionLocal
from app.api import analytics, customers, complaints, ai, auth as api_auth
from app.websocket import sockets
from app.database.seed import seed_db

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Customer Intelligence Platform API",
    description="Backend API for BFSI Platform",
    version="1.0.0"
)

# Setup CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(api_auth.router)
app.include_router(analytics.router)
app.include_router(customers.router)
app.include_router(complaints.router)
app.include_router(ai.router)
app.include_router(sockets.router)

# Seed database on startup
@app.on_event("startup")
def startup_event():
    db = SessionLocal()
    try:
        seed_db(db)
    finally:
        db.close()

@app.get("/")
def read_root():
    return {"message": "Welcome to the CIP Backend API. Go to /docs for Swagger UI."}

