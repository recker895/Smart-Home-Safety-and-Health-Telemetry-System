from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import database
import models
import schemas
import auth

router = APIRouter(prefix="/api/settings", tags=["System Settings"])

@router.get("", response_model=schemas.SystemSettings)
def get_system_settings(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_user)
):
    configs = db.query(models.Configuration).all()
    config_dict = {c.key: c.value for c in configs}
    
    # Prepare return schema with default fallbacks
    return schemas.SystemSettings(
        email_alerts_enabled=config_dict.get("email_alerts_enabled", "True").lower() == "true",
        email_recipient=config_dict.get("email_recipient", "recipient@example.com"),
        webhook_enabled=config_dict.get("webhook_enabled", "False").lower() == "true",
        webhook_url=config_dict.get("webhook_url", "https://example.com/webhook"),
        desktop_notifications_enabled=config_dict.get("desktop_notifications_enabled", "True").lower() == "true",
        simulation_mode=config_dict.get("simulation_mode", "True").lower() == "true"
    )

@router.post("", response_model=schemas.SystemSettings)
def update_system_settings(
    settings: schemas.SystemSettings,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(auth.get_current_admin_user)
):
    settings_dict = settings.dict()
    for key, value in settings_dict.items():
        db_config = db.query(models.Configuration).filter(models.Configuration.key == key).first()
        if db_config:
            db_config.value = str(value)
        else:
            db_config = models.Configuration(key=key, value=str(value), description=f"System setting: {key}")
            db.add(db_config)
            
    db.commit()
    return settings
