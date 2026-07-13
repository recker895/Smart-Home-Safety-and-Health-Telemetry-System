import threading
import time
import serial
import json
import logging
import random
import os
import sys
import numpy as np
from datetime import datetime
from typing import Dict, Any, List, Set
from fastapi import WebSocket
from sqlalchemy.orm import Session

# Add ml path to sys.path to import inference engine
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "ml")))
from inference import CSIInferenceEngine

from database import SessionLocal
import models
import schemas
from pipeline import CSISignalProcessor, CSIFrameParser
from notifier import AlertNotifier

logger = logging.getLogger("SerialReader")
logger.setLevel(logging.INFO)

import queue

# Thread-safe queue for sharing telemetry data with the main FastAPI thread
telemetry_queue = queue.Queue(maxsize=20)

class SerialReaderThread(threading.Thread):
    """Background thread that reads serial data, processes CSI, runs inference, and saves telemetry."""
    def __init__(self):
        super().__init__()
        self.daemon = True
        self._stop_event = threading.Event()
        self.parser = CSIFrameParser()
        self.active_connections: Set[WebSocket] = set()
        
        # Sliding buffer for sliding window analysis
        # Window size: 100 packets (~10 seconds at 10Hz)
        self.window_size = 100
        self.csi_window_data: List[np.ndarray] = []
        self.rssi_history: List[int] = []
        self.nf_history: List[int] = []
        
        # Load system settings
        self.settings = self._load_system_settings()
        
        # Initialize ML engine (this auto-trains if models are missing)
        self.ml_engine = CSIInferenceEngine()
        
        # Simulated states for simulation mode
        self._sim_breathing_phase = 0.0
        self._sim_state = "resting" # resting, moving, fall, empty
        self._sim_state_timer = 0
        
    def stop(self):
        self._stop_event.set()
        
    def register_websocket(self, websocket: WebSocket):
        self.active_connections.add(websocket)
        logger.info(f"WebSocket registered. Active channels: {len(self.active_connections)}")
        
    def unregister_websocket(self, websocket: WebSocket):
        self.active_connections.discard(websocket)
        logger.info(f"WebSocket unregistered. Active channels: {len(self.active_connections)}")

    def _load_system_settings(self) -> dict:
        db = SessionLocal()
        try:
            settings_obj = db.query(models.Configuration).all()
            settings_dict = {}
            for s in settings_obj:
                # Convert string boolean types
                if s.value.lower() == "true":
                    val = True
                elif s.value.lower() == "false":
                    val = False
                else:
                    val = s.value
                settings_dict[s.key] = val
            
            # Merging default fallbacks
            defaults = {
                "email_alerts_enabled": True,
                "email_recipient": "recipient@example.com",
                "webhook_enabled": False,
                "webhook_url": "https://example.com/webhook",
                "desktop_notifications_enabled": True,
                "simulation_mode": True,
                "serial_port": "COM3",
                "baud_rate": 921600
            }
            for k, v in defaults.items():
                if k not in settings_dict:
                    settings_dict[k] = v
            return settings_dict
        except Exception:
            # Fallback if DB table doesn't exist yet
            return {
                "email_alerts_enabled": True,
                "email_recipient": "recipient@example.com",
                "webhook_enabled": False,
                "webhook_url": "https://example.com/webhook",
                "desktop_notifications_enabled": True,
                "simulation_mode": True,
                "serial_port": "COM3",
                "baud_rate": 921600
            }
        finally:
            db.close()

    def update_settings(self, new_settings: dict):
        self.settings.update(new_settings)
        logger.info("SerialReader settings updated.")

    def run(self):
        logger.info("Smart Home Telemetry Background Engine Started.")
        
        while not self._stop_event.is_set():
            # Refresh settings from DB occasionally
            self.settings = self._load_system_settings()
            
            if self.settings.get("simulation_mode", True):
                self._run_simulation()
            else:
                self._run_hardware()
                
            time.sleep(0.1) # Cool down before retry

    def _run_hardware(self):
        port = self.settings.get("serial_port", "COM3")
        baud = self.settings.get("baud_rate", 921600)
        logger.info(f"Connecting to ESP32-S3 on port {port} at {baud}...")
        
        # Make sure device entry is online in DB
        self._set_device_status("online", port)
        
        try:
            ser = serial.Serial(port, baud, timeout=1)
            # Flush input buffers
            ser.reset_input_buffer()
            
            while not self._stop_event.is_set() and not self.settings.get("simulation_mode", False):
                if ser.in_waiting > 0:
                    data = ser.read(ser.in_waiting)
                    frames = self.parser.feed_bytes(data)
                    for frame in frames:
                        self._process_csi_packet(
                            frame["rssi"],
                            frame["noise_floor"],
                            frame["raw_csi"]
                        )
                time.sleep(0.01) # Avoid tight CPU loops
                
            ser.close()
        except serial.SerialException as e:
            logger.error(f"Serial communications error on {port}: {str(e)}")
            self._set_device_status("error", port)
            logger.info("Falling back to simulation mode due to hardware serial failure.")
            # Auto fallback to simulation mode to keep dashboard working
            self.settings["simulation_mode"] = True

    def _run_simulation(self):
        logger.info("Running in Simulation Mode...")
        self._set_device_status("offline", "COM_SIMULATOR")
        
        subcarriers = 64
        fs = 10.0 # 10 Hz simulation rate
        interval = 1.0 / fs
        
        while not self._stop_event.is_set() and self.settings.get("simulation_mode", True):
            start_time = time.time()
            
            # State transitions for simulation
            self._sim_state_timer -= 1
            if self._sim_state_timer <= 0:
                # Decide next state
                states = ["resting", "moving", "fall", "empty"]
                weights = [0.60, 0.20, 0.05, 0.15]
                self._sim_state = random.choices(states, weights=weights)[0]
                
                if self._sim_state == "resting":
                    self._sim_state_timer = random.randint(100, 300) # 10 - 30 seconds
                elif self._sim_state == "moving":
                    self._sim_state_timer = random.randint(30, 80) # 3 - 8 seconds
                elif self._sim_state == "fall":
                    self._sim_state_timer = random.randint(50, 100) # 5 - 10 seconds of lying still post fall
                elif self._sim_state == "empty":
                    self._sim_state_timer = random.randint(80, 200) # 8 - 20 seconds
            
            # Generate simulated CSI frame representing the selected state
            rssi = -50
            noise_floor = -95
            
            if self._sim_state == "empty":
                # Pure noise, no breathing
                raw_csi = np.random.normal(0, 0.02, (subcarriers, 2))
                rssi = -75
            elif self._sim_state == "resting":
                # Static breathing wave
                rssi = -45
                self._sim_breathing_phase += 2 * np.pi * (16.0 / 60.0) / fs # 16 Breaths per minute
                breathing_val = 0.5 * np.sin(self._sim_breathing_phase)
                # Apply same breathing value with random carrier phase offsets
                raw_csi = np.zeros((subcarriers, 2))
                for i in range(subcarriers):
                    phi = (i / subcarriers) * np.pi
                    raw_csi[i, 0] = breathing_val * np.cos(phi) + np.random.normal(0, 0.05)
                    raw_csi[i, 1] = breathing_val * np.sin(phi) + np.random.normal(0, 0.05)
            elif self._sim_state == "moving":
                # Random large amplitude changes
                rssi = -42
                raw_csi = np.random.normal(0, 1.2, (subcarriers, 2))
            elif self._sim_state == "fall":
                # A fall sequence has a massive burst of variance first, then silent flatline
                # Use remaining timer to trigger fall vs post-fall
                if self._sim_state_timer > 40:
                    # The impact
                    rssi = -38
                    raw_csi = np.random.normal(0, 3.8, (subcarriers, 2))
                else:
                    # Lying motionless post-fall
                    rssi = -48
                    raw_csi = np.random.normal(0, 0.015, (subcarriers, 2))
            
            # Flatten to match alternating I/Q byte structure
            flat_csi = (raw_csi.flatten() * 10).astype(np.int8)
            
            self._process_csi_packet(rssi, noise_floor, flat_csi)
            
            # Control rate
            elapsed = time.time() - start_time
            sleep_time = max(0, interval - elapsed)
            time.sleep(sleep_time)

    def _process_csi_packet(self, rssi: int, noise_floor: int, raw_csi: np.ndarray):
        """Processes a single incoming packet and pushes updates to sliding window."""
        # 1. Parse complex components (I & Q) and extract raw amplitude & phase
        amplitude, phase = CSISignalProcessor.extract_amplitude_and_phase(raw_csi)
        
        # 2. Append to histories
        self.csi_window_data.append(amplitude)
        self.rssi_history.append(rssi)
        self.nf_history.append(noise_floor)
        
        if len(self.csi_window_data) > self.window_size:
            self.csi_window_data.pop(0)
            self.rssi_history.pop(0)
            self.nf_history.pop(0)
            
        # 3. If window is full, run advanced DSP pipeline & ML predictions
        if len(self.csi_window_data) == self.window_size:
            csi_win = np.array(self.csi_window_data) # shape (100, 64)
            
            # Phase Calibration
            calibrated_phase = CSISignalProcessor.calibrate_phase(phase)
            
            # Subcarrier selection: Select subcarrier with the maximum variance in the respiration band
            # We select the subcarrier index with maximum variance across the window
            subcarrier_variances = np.var(csi_win, axis=0)
            best_subcarrier = np.argmax(subcarrier_variances)
            raw_breathing_1d = csi_win[:, best_subcarrier]
            
            # Hampel filtering to remove outliers
            hampel_cleaned = CSISignalProcessor.hampel_filter(raw_breathing_1d)
            
            # Butterworth Bandpass Filtering (0.15 - 0.5 Hz) for Respiration Signal Extraction
            fs = 10.0
            filtered_breathing = CSISignalProcessor.butter_bandpass_filter(hampel_cleaned, fs=fs)
            
            # Noise reduction via Savitzky-Golay filter
            smooth_breathing = CSISignalProcessor.reduce_noise_savgol(filtered_breathing)
            
            # Run ML Models Inference Engine
            avg_rssi = float(np.mean(self.rssi_history))
            avg_nf = float(np.mean(self.nf_history))
            
            predictions = self.ml_engine.run_inference(
                rssi=avg_rssi,
                noise_floor=avg_nf,
                csi_window=csi_win,
                csi_amplitude_1d=smooth_breathing,
                fs=fs
            )
            
            # Save results to DB
            self._save_telemetry_to_db(avg_rssi, avg_nf, csi_win, smooth_breathing, predictions)
            
            # Broadcast to active WebSockets
            self._broadcast_websocket_updates(avg_rssi, avg_nf, smooth_breathing, predictions)

    def _save_telemetry_to_db(
        self,
        rssi: float,
        noise_floor: float,
        csi_window: np.ndarray,
        breathing_waveform: np.ndarray,
        preds: dict
    ):
        db = SessionLocal()
        try:
            # Get active device
            device = db.query(models.Device).filter(models.Device.is_active == True).first()
            if not device:
                # Create a default device if none exists
                device = models.Device(name="Primary ESP32-S3", type="ESP32-S3-CSI", status="online")
                db.add(device)
                db.commit()
                db.refresh(device)
                
            # Create Telemetry log entry
            telemetry = models.Telemetry(
                device_id=device.id,
                rssi=int(rssi),
                noise_floor=int(noise_floor),
                presence=preds["presence"],
                fall_detected=preds["fall_detected"],
                anomaly=preds["is_anomaly"],
                signal_quality=preds["signal_quality"],
                csi_amplitude_mean=float(np.mean(csi_window))
            )
            db.add(telemetry)
            db.commit()
            db.refresh(telemetry)
            
            # Save Respiration telemetry entry
            waveform_str = ",".join([f"{val:.4f}" for val in breathing_waveform[-30:]]) # last 30 frames
            respiration = models.Respiration(
                telemetry_id=telemetry.id,
                respiration_rate=preds["respiration_rate"],
                waveform_chunk=waveform_str
            )
            db.add(respiration)
            
            # Handle events & notifications (e.g. Fall or Anomaly)
            if preds["fall_detected"]:
                # Create warning event in DB
                event = models.Event(
                    device_id=device.id,
                    type="Fall",
                    severity="critical",
                    description="A potential human fall has been detected by the CSI sensors.",
                    acknowledged=False
                )
                db.add(event)
                db.commit()
                db.refresh(event)
                
                # Dispatch alert across channels
                AlertNotifier.dispatch_alert(
                    alert_type="FALL_DETECTED",
                    severity="critical",
                    description=event.description,
                    settings=self.settings
                )
                
            elif preds["is_anomaly"]:
                event = models.Event(
                    device_id=device.id,
                    type="Anomaly",
                    severity="warning",
                    description="Anomalous wireless channel pattern detected in the room.",
                    acknowledged=False
                )
                db.add(event)
                db.commit()
                db.refresh(event)
                
                # Dispatch warning alert
                AlertNotifier.dispatch_alert(
                    alert_type="ANOMALOUS_PATTERN",
                    severity="warning",
                    description=event.description,
                    settings=self.settings
                )
                
            db.commit()
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to save telemetry to DB: {str(e)}")
        finally:
            db.close()

    def _broadcast_websocket_updates(
        self,
        rssi: float,
        noise_floor: float,
        breathing_waveform: np.ndarray,
        preds: dict
    ):
        # Convert waveform to list of floats for React chart
        waveform_list = breathing_waveform.tolist()
        
        # Take last 50 samples for smooth respiration waveform drawing
        chart_waveform = [float(x) for x in waveform_list[-50:]]
        
        update_data = {
            "timestamp": datetime.now().strftime("%H:%M:%S"),
            "rssi": int(rssi),
            "noise_floor": int(noise_floor),
            "presence": preds["presence"],
            "respiration_rate": float(preds["respiration_rate"]),
            "fall_detected": preds["fall_detected"],
            "anomaly": preds["is_anomaly"],
            "signal_quality": float(preds["signal_quality"]),
            "waveform": chart_waveform
        }
        
        try:
            if telemetry_queue.full():
                try:
                    telemetry_queue.get_nowait()
                except Exception:
                    pass
            telemetry_queue.put_nowait(update_data)
        except Exception as e:
            logger.error(f"Failed to queue telemetry update: {str(e)}")

    def _set_device_status(self, status: str, port: str):
        db = SessionLocal()
        try:
            device = db.query(models.Device).filter(models.Device.is_active == True).first()
            if device:
                device.status = status
                device.serial_port = port
                db.commit()
        except Exception as e:
            logger.error(f"Failed to update device status in DB: {str(e)}")
        finally:
            db.close()
