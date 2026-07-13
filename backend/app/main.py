from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import logging

# Import local modules
from database import engine, Base, SessionLocal
import models
import auth
from routes import auth as auth_route, live, history, status, device, settings, export
from serial_reader import SerialReaderThread

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("MainApp")

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Smart Home Safety & Health Telemetry API",
    description="Local contactless monitoring API using WiFi Channel State Information (CSI) for respiration, presence, and fall detection.",
    version="1.0.0"
)

# Enable CORS for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this to dashboard domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(auth_route.router)
app.include_router(live.router)
app.include_router(history.router)
app.include_router(status.router)
app.include_router(device.router)
app.include_router(settings.router)
app.include_router(export.router)

# Global background reader instance
serial_worker = SerialReaderThread()

@app.on_event("startup")
def startup_event():
    logger.info("Initializing Smart Home application database dependencies...")
    db = SessionLocal()
    try:
        # Create default administrator if not present
        admin_user = db.query(models.User).filter(models.User.username == "admin").first()
        if not admin_user:
            logger.info("Creating default admin account (username: admin, password: admin123)...")
            hashed_pwd = auth.get_password_hash("admin123")
            admin_user = models.User(
                username="admin",
                email="admin@smarthome.local",
                hashed_password=hashed_pwd,
                role="admin"
            )
            db.add(admin_user)
            
        # Create default device if not present
        default_dev = db.query(models.Device).first()
        if not default_dev:
            logger.info("Creating default ESP32-S3 wireless receiver node...")
            default_dev = models.Device(
                name="Living Room Sensor",
                type="ESP32-S3-CSI",
                serial_port="COM3",
                baud_rate=921600,
                channel=6,
                is_active=True,
                status="offline"
            )
            db.add(default_dev)
            
        # Insert default configurations
        defaults = {
            "email_alerts_enabled": "True",
            "email_recipient": "recipient@example.com",
            "webhook_enabled": "False",
            "webhook_url": "https://example.com/webhook",
            "desktop_notifications_enabled": "True",
            "simulation_mode": "True",
            "serial_port": "COM3",
            "baud_rate": "921600"
        }
        for k, v in defaults.items():
            conf = db.query(models.Configuration).filter(models.Configuration.key == k).first()
            if not conf:
                conf = models.Configuration(key=k, value=v, description=f"Default config for {k}")
                db.add(conf)
                
        db.commit()
    except Exception as e:
        logger.error(f"Error during startup database seed: {str(e)}")
        db.rollback()
    finally:
        db.close()
        
    # Start serial background loop
    logger.info("Starting background serial telemetry worker...")
    serial_worker.start()

@app.on_event("shutdown")
def shutdown_event():
    logger.info("Shutting down background telemetry worker...")
    serial_worker.stop()
    serial_worker.join(timeout=3)
    logger.info("Application shutdown cleanup completed.")

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
