from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
import datetime
from database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(String, default="user") # admin, user
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

class Device(Base):
    __tablename__ = "devices"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    type = Column(String, default="ESP32-S3-CSI")
    mac_address = Column(String, unique=True, index=True, nullable=True)
    status = Column(String, default="offline") # online, offline, error
    ip_address = Column(String, nullable=True)
    serial_port = Column(String, default="COM3") # or /dev/ttyUSB0
    baud_rate = Column(Integer, default=921600)
    channel = Column(Integer, default=6)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    telemetries = relationship("Telemetry", back_populates="device", cascade="all, delete-orphan")

class Telemetry(Base):
    __tablename__ = "telemetry"
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow, index=True)
    device_id = Column(Integer, ForeignKey("devices.id"), nullable=False)
    rssi = Column(Integer, nullable=False)
    noise_floor = Column(Integer, nullable=False)
    presence = Column(Boolean, default=False)
    fall_detected = Column(Boolean, default=False)
    anomaly = Column(Boolean, default=False)
    signal_quality = Column(Float, default=100.0)
    csi_amplitude_mean = Column(Float, nullable=False)
    raw_data_path = Column(String, nullable=True)

    device = relationship("Device", back_populates="telemetries")
    respirations = relationship("Respiration", back_populates="telemetry", cascade="all, delete-orphan")

class Respiration(Base):
    __tablename__ = "respiration"
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow, index=True)
    telemetry_id = Column(Integer, ForeignKey("telemetry.id"), nullable=False)
    respiration_rate = Column(Float, default=0.0)
    # Store dynamic waveform snippet as comma-separated values
    waveform_chunk = Column(Text, nullable=True)

    telemetry = relationship("Telemetry", back_populates="respirations")

class Event(Base):
    __tablename__ = "events"
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow, index=True)
    device_id = Column(Integer, ForeignKey("devices.id"), nullable=False)
    type = Column(String, nullable=False) # Fall, Presence_Change, Anomaly, Disconnect
    severity = Column(String, default="info") # info, warning, critical
    description = Column(String, nullable=False)
    acknowledged = Column(Boolean, default=False)

    alerts = relationship("Alert", back_populates="event", cascade="all, delete-orphan")

class Alert(Base):
    __tablename__ = "alerts"
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow, index=True)
    event_id = Column(Integer, ForeignKey("events.id"), nullable=False)
    status = Column(String, default="pending") # pending, sent, failed
    type = Column(String, nullable=False) # Email, Webhook, Desktop
    sent_to = Column(String, nullable=False)

    event = relationship("Event", back_populates="alerts")

class Configuration(Base):
    __tablename__ = "configurations"
    id = Column(Integer, primary_key=True, index=True)
    key = Column(String, unique=True, index=True, nullable=False)
    value = Column(String, nullable=False)
    description = Column(String, nullable=True)

class Analytics(Base):
    __tablename__ = "analytics"
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow, index=True)
    metric_name = Column(String, nullable=False) # daily_breaths_avg, fall_count, active_hours
    value = Column(Float, nullable=False)
    unit = Column(String, nullable=True)
