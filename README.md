# Railway Track Fittings Inspection System

Complete AI-enabled Railway Track Fittings Identification & Inspection System for Indian Railways.

## Project Structure

```
railway-inspection-system/
├── backend/          # FastAPI backend
├── frontend/         # Next.js frontend
├── BACKEND_README.md # Backend documentation
└── FRONTEND_README.md # Frontend documentation
```

## Quick Start

### Backend Setup

```bash
cd backend
pip install -r requirements.txt
# Configure DATABASE_URL in backend/database.py
uvicorn backend.main:app --reload --port 8000
```

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Visit http://localhost:3000

## Features

- 🔐 Employee authentication (Inspector/Engineer/Depot Officer)
- 📱 QR code scanning for track fittings
- 📋 Item details with full inspection history
- ✏️ Inspection form with image upload
- 🤖 AI-based risk scoring (rule-based, explainable)
- 📊 Real-time dashboard with analytics
- 📦 Inventory management
- 🏢 Vendor performance tracking

## Tech Stack

**Backend:**
- Python, FastAPI, PostgreSQL, SQLAlchemy, Pydantic

**Frontend:**
- Next.js 16, TypeScript, Tailwind CSS, Radix UI

## API Documentation

Once backend is running:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## License

Government-grade system for Indian Railways
