from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import database
import models
import schemas
import auth

router = APIRouter(prefix="/api/history", tags=["Historical Analytics"])

@router.get("/telemetry", response_model=List[schemas.TelemetryResponse])
def get_telemetry_history(
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    query = db.query(models.Telemetry)
    
    if start_date:
        query = query.filter(models.Telemetry.timestamp >= start_date)
    if end_date:
        query = query.filter(models.Telemetry.timestamp <= end_date)
        
    return query.order_by(models.Telemetry.timestamp.desc()).limit(limit).offset(offset).all()

@router.get("/respiration", response_model=List[schemas.RespirationResponse])
def get_respiration_history(
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    return (
        db.query(models.Respiration)
        .order_by(models.Respiration.timestamp.desc())
        .limit(limit)
        .offset(offset)
        .all()
    )

@router.get("/events", response_model=List[schemas.EventResponse])
def get_event_history(
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    severity: Optional[str] = None,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    query = db.query(models.Event)
    if severity:
        query = query.filter(models.Event.severity == severity)
    return query.order_by(models.Event.timestamp.desc()).limit(limit).offset(offset).all()

@router.get("/alerts", response_model=List[schemas.AlertResponse])
def get_alert_history(
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    return (
        db.query(models.Alert)
        .order_by(models.Alert.timestamp.desc())
        .limit(limit)
        .offset(offset)
        .all()
    )

@router.post("/events/{event_id}/acknowledge", response_model=schemas.EventResponse)
def acknowledge_event(
    event_id: int,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    event = db.query(models.Event).filter(models.Event.id == event_id).first()
    if not event:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )
    event.acknowledged = True
    db.commit()
    db.refresh(event)
    return event
