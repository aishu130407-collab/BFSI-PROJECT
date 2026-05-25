# Backend for Customer Intelligence Platform

This is the Python FastAPI backend system designed for the BFSI Customer Intelligence Platform.

## Features Currently Implemented
- **Scaffolding:** Full enterprise structure.
- **Database:** SQLAlchemy setup with SQLite fallback, ready for PostgreSQL.
- **Authentication:** JWT structure with `auth.py`.
- **APIs:** 
  - `GET /analytics/overview` (serves the frontend dashboard data)
  - `GET /customers`, `POST /customers`
  - `GET /complaints`, `POST /complaints`

## Setup Instructions
1. Navigate to this directory: `cd backend`
2. Create virtual environment: `python -m venv venv`
3. Activate it: `venv\Scripts\activate` (Windows)
4. Install dependencies: `pip install -r requirements.txt`
5. Run server: `uvicorn app.main:app --reload`
6. Access API docs at `http://localhost:8000/docs`

## Docker Setup
Run `docker-compose up -d` to spin up PostgreSQL and Redis.
