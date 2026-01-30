"""SQLAlchemy models for item master and inspection logs."""

from datetime import date, datetime
from sqlalchemy import Column, Date, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from .database import Base


class ItemMaster(Base):
    """Represents a track fitting item produced by vendors and tracked by QR."""

    __tablename__ = "item_master"

    item_id = Column(String, primary_key=True, index=True)
    item_type = Column(String, nullable=False)
    vendor_name = Column(String, nullable=False)
    batch_no = Column(String, nullable=False)
    manufacture_date = Column(Date, nullable=False)
    warranty_upto = Column(Date, nullable=False)

    # Extra operational fields for inventory and reporting convenience.
    depot = Column(String, nullable=True)
    available_stock = Column(Integer, nullable=True, default=0)
    last_scanned_date = Column(DateTime, nullable=True)

    inspections = relationship("InspectionLog", back_populates="item", cascade="all, delete")


class InspectionLog(Base):
    """Captures each inspection performed against an item."""

    __tablename__ = "inspection_log"

    inspection_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    item_id = Column(String, ForeignKey("item_master.item_id"), nullable=False, index=True)
    inspector_name = Column(String, nullable=False)
    defect_type = Column(String, nullable=False)
    severity = Column(String, nullable=False)  # LOW, MEDIUM, HIGH from client input
    remarks = Column(Text, nullable=True)
    image_path = Column(String, nullable=True)
    track_section = Column(String, nullable=False)
    gps_location = Column(String, nullable=True)
    inspection_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    risk_score = Column(Float, nullable=False, default=0.0)
    risk_level = Column(String, nullable=False, default="LOW")

    item = relationship("ItemMaster", back_populates="inspections")
