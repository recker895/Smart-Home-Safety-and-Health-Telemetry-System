from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import database
import models
import schemas
import auth

router = APIRouter(prefix="/api/device", tags=["Device Management"])

@router.get("", response_model=schemas.DeviceResponse)
def get_active_device(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    device = db.query(models.Device).filter(models.Device.is_active == True).first()
    if not device:
        raise HTTPException(
            status_code=404,
            detail="No active CSI receiver device found"
        )
    return device

@router.post("", response_model=schemas.DeviceResponse)
def register_device(
    device: schemas.DeviceCreate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_admin_user)
):
    # Set all existing devices to inactive
    db.query(models.Device).update({models.Device.is_active: False})
    
    new_device = models.Device(
        name=device.name,
        type=device.type,
        mac_address=device.mac_address,
        serial_port=device.serial_port,
        baud_rate=device.baud_rate,
        channel=device.channel,
        is_active=True,
        status="offline"
    )
    db.add(new_device)
    db.commit()
    db.refresh(new_device)
    return new_device

@router.patch("/{device_id}", response_model=schemas.DeviceResponse)
def update_device(
    device_id: int,
    device_update: schemas.DeviceUpdate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_admin_user)
):
    device = db.query(models.Device).filter(models.Device.id == device_id).first()
    if not device:
        raise HTTPException(
            status_code=404,
            detail="Device not found"
        )
    
    update_data = device_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(device, key, value)
        
    db.commit()
    db.refresh(device)
    return device
