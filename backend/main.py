"""FastAPI entrypoint for AI-enabled Railway Track Inspection backend."""

import os
import time
from datetime import date
from pathlib import Path
from typing import Optional
from fastapi import Depends, FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from . import crud
from .database import Base, SessionLocal, engine, get_db
from .schemas import (
    DashboardSummary,
    InspectionCreate,
    InspectionResult,
    InventoryItem,
    ItemResponse,
    LoginRequest,
    LoginResponse,
)
from .seed import seed_database

# Ensure DB schema exists.
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Railway Track Fittings Identification & Inspection API")

# Allow all origins for simplicity; adjust per deployment needs.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Directory for storing uploaded inspection images.
BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@app.on_event("startup")
def startup_event():
    """Populate database with demo data on startup if empty."""
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()


@app.post("/login", response_model=LoginResponse)
def login(payload: LoginRequest):
    """Mock authentication; maps employee prefixes to roles."""
    if not payload.employee_id or not payload.password:
        raise HTTPException(status_code=400, detail="Missing credentials")

    emp = payload.employee_id.upper()
    if emp.startswith("ENG"):
        role = "Engineer"
    elif emp.startswith("INS"):
        role = "Inspector"
    elif emp.startswith("DEP"):
        role = "Depot Officer"
    else:
        role = "Inspector"

    # Simple password check to keep API realistic without real auth.
    if payload.password != "railway@123":
        raise HTTPException(status_code=401, detail="Invalid credentials")

    return LoginResponse(role=role)


@app.get("/item/{item_id}", response_model=ItemResponse)
def get_item(item_id: str, db: Session = Depends(get_db)):
    """Return item details, warranty status, and inspection history."""
    item = crud.get_item(db, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    inspections = crud.get_inspections_for_item(db, item_id)
    warranty_status = "Expired" if item.warranty_upto < date.today() else "Valid"

    return ItemResponse(
        item_id=item.item_id,
        item_type=item.item_type,
        vendor_name=item.vendor_name,
        batch_no=item.batch_no,
        manufacture_date=item.manufacture_date,
        warranty_upto=item.warranty_upto,
        depot=item.depot,
        available_stock=item.available_stock,
        last_scanned_date=item.last_scanned_date,
        warranty_status=warranty_status,
        inspections=inspections,
    )


@app.post("/inspection", response_model=InspectionResult)
async def create_inspection(
    item_id: str = Form(...),
    inspector_name: str = Form(...),
    defect_type: str = Form(...),
    severity: str = Form(...),
    remarks: Optional[str] = Form(None),
    track_section: str = Form(...),
    gps_location: Optional[str] = Form(None),
    image: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
):
    """Handle new inspection submissions, save image, and compute risk."""
    item = crud.get_item(db, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")

    image_path = None
    if image:
        ext = os.path.splitext(image.filename)[1]
        safe_name = f"{item_id}-{inspector_name}".replace(" ", "_")
        file_name = f"{safe_name}-{int(time.time())}{ext}"
        dest = UPLOAD_DIR / file_name
        content = await image.read()
        dest.write_bytes(content)
        image_path = str(dest)

    payload = InspectionCreate(
        item_id=item_id,
        inspector_name=inspector_name,
        defect_type=defect_type,
        severity=severity.upper(),
        remarks=remarks,
        track_section=track_section,
        gps_location=gps_location,
    )

    log, recommendation = crud.create_inspection(db, item=item, payload=payload, image_path=image_path)
    
    # Use Pydantic schema for proper serialization (handles datetime automatically)
    from .schemas import InspectionResult
    result = InspectionResult(
        inspection_id=log.inspection_id,
        item_id=log.item_id,
        inspector_name=log.inspector_name,
        defect_type=log.defect_type,
        severity=log.severity,
        remarks=log.remarks,
        image_path=log.image_path,
        track_section=log.track_section,
        gps_location=log.gps_location,
        inspection_date=log.inspection_date,
        risk_score=log.risk_score,
        risk_level=log.risk_level,
        recommendation=recommendation,
    )
    return result


@app.get("/dashboard/summary", response_model=DashboardSummary)
def dashboard_summary(db: Session = Depends(get_db)):
    """Return aggregated dashboard metrics."""
    return DashboardSummary(
        vendor_performance=crud.vendor_performance(db),
        high_risk_count=crud.high_risk_count(db),
        warranty_expired_count=crud.warranty_expired_count(db),
        total_inspections=crud.total_inspections_count(db),
        defects_found=crud.defects_found_count(db),
    )


@app.get("/inventory", response_model=list[InventoryItem])
def inventory(db: Session = Depends(get_db)):
    """Provide inventory-style view required by UI."""
    rows = crud.inventory_view(db)
    return [
        InventoryItem(
            item_type=item_type,
            depot=depot or "",
            available_stock=available_stock or 0,
            last_scanned_date=last_scanned_date,
        )
        for item_type, depot, available_stock, last_scanned_date in rows
    ]


@app.post("/admin/seed")
def reseed(db: Session = Depends(get_db)):
    """Re-run seeding to add missing items (idempotent)."""
    seed_database(db)
    return {"status": "ok", "message": "Database seeding completed"}


@app.post("/admin/populate-data")
def populate_data(db: Session = Depends(get_db)):
    """Add comprehensive inspection data for dashboard (idempotent)."""
    from sqlalchemy import select, func
    from .models import InspectionLog
    from datetime import datetime, timedelta
    
    # Check if we already have many inspections
    existing_count = db.execute(select(func.count()).select_from(InspectionLog)).scalar() or 0
    
    if existing_count < 20:  # Only add if we have less than 20 inspections
        seed_database(db)  # This will add inspections if count is 0
    
    return {
        "status": "ok",
        "message": f"Data population completed. Current inspections: {existing_count}",
        "inspections_count": existing_count
    }


@app.get("/")
def health():
    """Health-check endpoint."""
    return {"status": "ok", "service": "Railway Track Inspection API"}
