from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
import pandas as pd
import io
from datetime import datetime
from typing import Optional
import database
import models
import auth

router = APIRouter(prefix="/api/export", tags=["Data Export"])

@router.get("/telemetry")
def export_telemetry_data(
    format: str = Query("csv", regex="^(csv|json)$"),
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Exports historical CSI telemetry data as CSV or JSON."""
    query = db.query(models.Telemetry)
    
    if start_date:
        query = query.filter(models.Telemetry.timestamp >= start_date)
    if end_date:
        query = query.filter(models.Telemetry.timestamp <= end_date)
        
    records = query.order_by(models.Telemetry.timestamp.desc()).all()
    
    # Flatten records into a Pandas DataFrame
    data = []
    for r in records:
        data.append({
            "id": r.id,
            "timestamp": r.timestamp.isoformat(),
            "device_id": r.device_id,
            "rssi": r.rssi,
            "noise_floor": r.noise_floor,
            "presence": r.presence,
            "fall_detected": r.fall_detected,
            "anomaly": r.anomaly,
            "signal_quality": r.signal_quality,
            "csi_amplitude_mean": r.csi_amplitude_mean
        })
        
    df = pd.DataFrame(data)
    
    if format == "csv":
        output = io.StringIO()
        df.to_csv(output, index=False)
        output.seek(0)
        return StreamingResponse(
            io.BytesIO(output.read().encode("utf-8")),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename=telemetry_export_{int(datetime.now().timestamp())}.csv"}
        )
    else: # json
        output = df.to_json(orient="records")
        return StreamingResponse(
            io.BytesIO(output.encode("utf-8")),
            media_type="application/json",
            headers={"Content-Disposition": f"attachment; filename=telemetry_export_{int(datetime.now().timestamp())}.json"}
        )

@router.get("/events")
def export_events_data(
    format: str = Query("csv", regex="^(csv|json)$"),
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    """Exports system security events (e.g. Falls, Anomalies) as CSV or JSON."""
    records = db.query(models.Event).order_by(models.Event.timestamp.desc()).all()
    
    data = []
    for r in records:
        data.append({
            "id": r.id,
            "timestamp": r.timestamp.isoformat(),
            "device_id": r.device_id,
            "type": r.type,
            "severity": r.severity,
            "description": r.description,
            "acknowledged": r.acknowledged
        })
        
    df = pd.DataFrame(data)
    
    if format == "csv":
        output = io.StringIO()
        df.to_csv(output, index=False)
        output.seek(0)
        return StreamingResponse(
            io.BytesIO(output.read().encode("utf-8")),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename=events_export_{int(datetime.now().timestamp())}.csv"}
        )
    else:
        output = df.to_json(orient="records")
        return StreamingResponse(
            io.BytesIO(output.encode("utf-8")),
            media_type="application/json",
            headers={"Content-Disposition": f"attachment; filename=events_export_{int(datetime.now().timestamp())}.json"}
        )
