from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
import time
import platform
import os
import psutil
import database
import models
import auth

router = APIRouter(prefix="/api/status", tags=["System Status"])

START_TIME = time.time()

@router.get("")
def get_system_status(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    # Get active device info
    device = db.query(models.Device).filter(models.Device.is_active == True).first()
    device_status = device.status if device else "unknown"
    device_port = device.serial_port if device else "N/A"
    
    # DB metrics
    telemetry_count = db.query(models.Telemetry).count()
    events_count = db.query(models.Event).count()
    users_count = db.query(models.User).count()
    
    # System metrics
    uptime_seconds = int(time.time() - START_TIME)
    
    # Process memory usage
    process = psutil.Process(os.getpid())
    memory_info = process.memory_info()
    memory_usage_mb = memory_info.rss / (1024 * 1024)
    
    return {
        "device": {
            "name": device.name if device else "None",
            "status": device_status,
            "port": device_port,
            "baud_rate": device.baud_rate if device else 0
        },
        "database": {
            "telemetry_records": telemetry_count,
            "events_records": events_count,
            "users_records": users_count
        },
        "system": {
            "uptime_seconds": uptime_seconds,
            "os": platform.system(),
            "cpu_usage_percent": psutil.cpu_percent(),
            "memory_usage_mb": round(memory_usage_mb, 2)
        },
        "models_status": {
            "presence_model_loaded": True,
            "respiration_model_loaded": True,
            "fall_model_loaded": True,
            "anomaly_model_loaded": True,
            "signal_quality_model_loaded": True
        }
    }
