"""Database operations used by route handlers."""

from datetime import datetime
from typing import List, Optional, Tuple
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from . import ai
from .models import InspectionLog, ItemMaster


def get_item(db: Session, item_id: str) -> Optional[ItemMaster]:
    """Return an item by its QR code ID."""
    return db.get(ItemMaster, item_id)


def get_inspections_for_item(db: Session, item_id: str) -> List[InspectionLog]:
    """Fetch all inspections for an item ordered newest first."""
    stmt = select(InspectionLog).where(InspectionLog.item_id == item_id).order_by(
        InspectionLog.inspection_date.desc()
    )
    return list(db.scalars(stmt).all())


def create_inspection(
    db: Session, *, item: ItemMaster, payload, image_path: Optional[str]
) -> Tuple[InspectionLog, str]:
    """
    Persist a new inspection and compute risk.
    Returns the inspection row and recommendation.
    """
    existing = get_inspections_for_item(db, item.item_id)
    log = InspectionLog(
        item_id=item.item_id,
        inspector_name=payload.inspector_name,
        defect_type=payload.defect_type,
        severity=payload.severity.upper(),
        remarks=payload.remarks,
        image_path=image_path,
        track_section=payload.track_section,
        gps_location=payload.gps_location,
        inspection_date=datetime.utcnow(),
    )

    score, level, recommendation = ai.calculate_risk(item, log, existing)
    log.risk_score = score
    log.risk_level = level

    db.add(log)

    # Update last scanned date for inventory views.
    item.last_scanned_date = log.inspection_date
    db.commit()
    db.refresh(log)
    return log, recommendation


def vendor_performance(db: Session) -> dict:
    """
    Simple vendor performance based on average risk (lower is better).
    Returns dict {vendor: average_risk}
    """
    stmt = (
        select(ItemMaster.vendor_name, func.avg(InspectionLog.risk_score))
        .join(InspectionLog, InspectionLog.item_id == ItemMaster.item_id)
        .group_by(ItemMaster.vendor_name)
    )
    results = db.execute(stmt).all()
    return {vendor: round(avg or 0, 2) for vendor, avg in results}


def high_risk_count(db: Session) -> int:
    """Count inspections with HIGH risk."""
    stmt = select(func.count()).select_from(InspectionLog).where(
        InspectionLog.risk_level == "HIGH"
    )
    return db.scalar(stmt) or 0


def warranty_expired_count(db: Session) -> int:
    """Count items whose warranty has lapsed."""
    today = datetime.utcnow().date()
    stmt = select(func.count()).select_from(ItemMaster).where(ItemMaster.warranty_upto < today)
    return db.scalar(stmt) or 0


def total_inspections_count(db: Session) -> int:
    """Count total number of inspections."""
    stmt = select(func.count()).select_from(InspectionLog)
    return db.scalar(stmt) or 0


def defects_found_count(db: Session) -> int:
    """Count inspections where defect_type is not 'None'."""
    stmt = (
        select(func.count())
        .select_from(InspectionLog)
        .where(InspectionLog.defect_type != "None")
    )
    return db.scalar(stmt) or 0


def inventory_view(db: Session):
    """Return basic inventory style projection for UI."""
    stmt = select(
        ItemMaster.item_type,
        ItemMaster.depot,
        ItemMaster.available_stock,
        ItemMaster.last_scanned_date,
    )
    return db.execute(stmt).all()
