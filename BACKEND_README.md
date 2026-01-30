# Railway Track Fittings Inspection System - Backend

AI-enabled Railway Track Fittings Identification & Inspection System for Indian Railways.

## Tech Stack

- **Python 3.x**
- **FastAPI** - Modern web framework
- **PostgreSQL** - Database
- **SQLAlchemy** - ORM
- **Pydantic** - Data validation

## Setup

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Configure database:**
   - Create PostgreSQL database: `railway_inspection`
   - Update `DATABASE_URL` in `backend/database.py` or set environment variable:
   ```bash
   export DATABASE_URL="postgresql://postgres:YOUR_PASSWORD@localhost:5432/railway_inspection"
   ```

3. **Run the server:**
```bash
uvicorn backend.main:app --reload --port 8000
```

4. **API Documentation:**
   - Swagger UI: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

## API Endpoints

- `POST /login` - User authentication
- `GET /item/{item_id}` - Get item details and inspection history
- `POST /inspection` - Submit new inspection
- `GET /dashboard/summary` - Dashboard metrics
- `GET /inventory` - Inventory view
- `POST /admin/seed` - Seed database with sample data

## Database Models

- **ItemMaster** - Track fitting items (Elastic Rail Clips, Rail Pads, Liners, Sleepers)
- **InspectionLog** - Inspection records with AI risk scoring

## AI Risk Scoring

Rule-based, explainable risk scoring system that considers:
- Defect severity (LOW/MEDIUM/HIGH)
- Warranty status
- Repeated inspections
- Recent inspection frequency
