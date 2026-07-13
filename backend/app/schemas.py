from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

# --- User Schemas ---
class UserBase(BaseModel):
    username: str
    email: EmailStr
    role: Optional[str] = "user"

class UserCreate(UserBase):
    password: str

class UserResponse(UserBase):
    id: int
    created_at: datetime

    class Config:
        orm_mode = True

class LoginRequest(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

# --- Device Schemas ---
class DeviceBase(BaseModel):
    name: str
    type: Optional[str] = "ESP32-S3-CSI"
    mac_address: Optional[str] = None
    serial_port: Optional[str] = "COM3"
    baud_rate: Optional[int] = 921600
    channel: Optional[int] = 6
    is_active: Optional[bool] = True

class DeviceCreate(DeviceBase):
    pass

class DeviceUpdate(BaseModel):
    name: Optional[str] = None
    serial_port: Optional[str] = None
    baud_rate: Optional[int] = None
    channel: Optional[int] = None
    is_active: Optional[bool] = None
    status: Optional[str] = None

class DeviceResponse(DeviceBase):
    id: int
    status: str
    created_at: datetime

    class Config:
        orm_mode = True

# --- Telemetry & Respiration Schemas ---
class TelemetryResponse(BaseModel):
    id: int
    timestamp: datetime
    device_id: int
    rssi: int
    noise_floor: int
    presence: bool
    fall_detected: bool
    anomaly: bool
    signal_quality: float
    csi_amplitude_mean: float

    class Config:
        orm_mode = True

class RespirationResponse(BaseModel):
    id: int
    timestamp: datetime
    telemetry_id: int
    respiration_rate: float
    waveform_chunk: Optional[str] = None

    class Config:
        orm_mode = True

class LiveDataUpdate(BaseModel):
    timestamp: str
    rssi: int
    noise_floor: int
    presence: bool
    respiration_rate: float
    fall_detected: bool
    anomaly: bool
    signal_quality: float
    waveform: List[float]

# --- Event & Alert Schemas ---
class EventResponse(BaseModel):
    id: int
    timestamp: datetime
    device_id: int
    type: str
    severity: str
    description: str
    acknowledged: bool

    class Config:
        orm_mode = True

class AlertResponse(BaseModel):
    id: int
    timestamp: datetime
    event_id: int
    status: str
    type: str
    sent_to: str

    class Config:
        orm_mode = True

# --- Configuration Schemas ---
class ConfigBase(BaseModel):
    key: str
    value: str
    description: Optional[str] = None

class ConfigResponse(ConfigBase):
    id: int

    class Config:
        orm_mode = True

# --- Analytics Schemas ---
class AnalyticsResponse(BaseModel):
    id: int
    timestamp: datetime
    metric_name: str
    value: float
    unit: Optional[str] = None

    class Config:
        orm_mode = True

# --- Global Settings Schema ---
class SystemSettings(BaseModel):
    email_alerts_enabled: bool = True
    email_recipient: str = "recipient@example.com"
    webhook_enabled: bool = False
    webhook_url: str = "https://example.com/webhook"
    desktop_notifications_enabled: bool = True
    simulation_mode: bool = True
