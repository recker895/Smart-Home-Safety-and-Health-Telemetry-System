import os
import numpy as np
from typing import Dict, Any, Optional
from ml_models import (
    PresenceClassifier,
    RespirationEstimator,
    FallDetector,
    AnomalyDetector,
    SignalQualityPredictor
)
from train import train_and_save_models

class CSIInferenceEngine:
    """Consolidated inference engine to run predictions using all five models."""
    def __init__(self, models_dir: Optional[str] = None):
        if models_dir is None:
            models_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "models")
        self.models_dir = models_dir

        # Train models if they do not exist to ensure out-of-the-box functionality
        if not self._models_exist():
            print("Models not found in target directory. Initiating auto-training...")
            train_and_save_models(self.models_dir)

        # Load models
        self.presence_clf = PresenceClassifier()
        self.presence_clf.load(os.path.join(self.models_dir, "presence_model.joblib"))

        self.respiration_est = RespirationEstimator()
        self.respiration_est.load(os.path.join(self.models_dir, "respiration_model.joblib"))

        self.fall_det = FallDetector()
        self.fall_det.load(os.path.join(self.models_dir, "fall_model.joblib"))

        self.anomaly_det = AnomalyDetector()
        self.anomaly_det.load(os.path.join(self.models_dir, "anomaly_model.joblib"))

        self.signal_quality = SignalQualityPredictor()
        self.signal_quality.load(os.path.join(self.models_dir, "signal_quality_model.joblib"))

    def _models_exist(self) -> bool:
        required_models = [
            "presence_model.joblib",
            "respiration_model.joblib",
            "fall_model.joblib",
            "anomaly_model.joblib",
            "signal_quality_model.joblib"
        ]
        return all(os.path.exists(os.path.join(self.models_dir, f)) for f in required_models)

    def run_inference(
        self,
        rssi: float,
        noise_floor: float,
        csi_window: np.ndarray,
        csi_amplitude_1d: np.ndarray,
        fs: float = 10.0
    ) -> Dict[str, Any]:
        """
        Runs all models on the current data window.
        csi_window: shape (window_len, subcarriers)
        csi_amplitude_1d: shape (window_len,) - the filtered 1D signal (PCA / subcarrier selection)
        """
        # 1. Human Presence
        presence = self.presence_clf.predict(csi_window)

        # 2. Respiration Rate (only meaningful if someone is present)
        if presence == 1:
            respiration_rate = self.respiration_est.predict(csi_amplitude_1d, fs)
        else:
            respiration_rate = 0.0

        # 3. Fall Detection
        fall_detected = self.fall_det.predict(csi_window) if presence == 1 else 0

        # 4. Anomaly Detection
        is_anomaly = self.anomaly_det.predict_anomaly(csi_window)

        # 5. Signal Quality
        quality = self.signal_quality.predict(rssi, noise_floor, csi_window)

        return {
            "presence": bool(presence),
            "respiration_rate": float(respiration_rate),
            "fall_detected": bool(fall_detected),
            "is_anomaly": bool(is_anomaly),
            "signal_quality": float(quality)
        }
