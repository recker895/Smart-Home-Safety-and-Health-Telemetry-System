import numpy as np
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor, IsolationForest
from sklearn.preprocessing import StandardScaler
import joblib
import os

class PresenceClassifier:
    """Classifies human presence (1) vs absence (0) based on CSI statistical features."""
    def __init__(self):
        self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.scaler = StandardScaler()
        
    def extract_features(self, csi_window: np.ndarray) -> np.ndarray:
        """
        Extracts features from a window of CSI amplitude.
        csi_window: shape (window_len, subcarriers)
        """
        # Calculate amplitude variance, standard deviation, mean, and entropy per subcarrier
        mean = np.mean(csi_window, axis=0)
        std = np.std(csi_window, axis=0)
        var = np.var(csi_window, axis=0)
        mad = np.mean(np.abs(csi_window - mean), axis=0) # Mean Absolute Deviation
        
        # Combine statistics across all subcarriers
        features = np.hstack([
            np.mean(mean), np.std(mean),
            np.mean(std), np.std(std),
            np.mean(var), np.std(var),
            np.mean(mad), np.std(mad),
            np.percentile(csi_window, 90) - np.percentile(csi_window, 10) # overall dynamic range
        ])
        return features

    def train(self, X_raw: list, y: np.ndarray):
        """
        X_raw: List of 2D numpy arrays, each of shape (window_len, subcarriers)
        y: numpy array of labels (0 or 1)
        """
        X_feat = np.array([self.extract_features(x) for x in X_raw])
        X_scaled = self.scaler.fit_transform(X_feat)
        self.model.fit(X_scaled, y)

    def predict(self, csi_window: np.ndarray) -> int:
        feat = self.extract_features(csi_window).reshape(1, -1)
        feat_scaled = self.scaler.transform(feat)
        return int(self.model.predict(feat_scaled)[0])

    def save(self, filepath: str):
        joblib.dump({"model": self.model, "scaler": self.scaler}, filepath)

    def load(self, filepath: str):
        data = joblib.load(filepath)
        self.model = data["model"]
        self.scaler = data["scaler"]


class RespirationEstimator:
    """Estimates respiration rate (breaths per minute) from CSI amplitude."""
    def __init__(self):
        # A regressor to refine breathing rate based on spectral features
        self.model = RandomForestRegressor(n_estimators=100, random_state=42)
        self.scaler = StandardScaler()

    def extract_spectral_features(self, csi_amplitude_1d: np.ndarray, fs: float) -> np.ndarray:
        """
        Extracts features from the dominant breathing signal (1D).
        csi_amplitude_1d: filtered first principal component or main subcarrier
        """
        # Compute FFT
        n = len(csi_amplitude_1d)
        fft_vals = np.abs(np.fft.rfft(csi_amplitude_1d))
        fft_freqs = np.fft.rfftfreq(n, d=1/fs)
        
        # Filter for human respiration band: 0.15 Hz to 0.4 Hz (9 to 24 breaths per minute)
        resp_band = (fft_freqs >= 0.1) & (fft_freqs <= 0.5)
        freqs_band = fft_freqs[resp_band]
        vals_band = fft_vals[resp_band]
        
        if len(vals_band) == 0:
            return np.zeros(6)
            
        peak_idx = np.argmax(vals_band)
        peak_freq = freqs_band[peak_idx]
        
        # Spectral energy, spectral entropy, and peak frequency features
        total_energy = np.sum(vals_band)
        peak_energy = vals_band[peak_idx]
        energy_ratio = peak_energy / (total_energy + 1e-6)
        
        # Mean & variance of the frequency components
        mean_freq = np.average(freqs_band, weights=vals_band)
        var_freq = np.average((freqs_band - mean_freq)**2, weights=vals_band)
        
        return np.array([
            peak_freq * 60.0, # Peak frequency converted to BPM
            energy_ratio,
            total_energy,
            mean_freq * 60.0,
            np.sqrt(var_freq) * 60.0,
            np.max(csi_amplitude_1d) - np.min(csi_amplitude_1d) # amplitude range
        ])

    def train(self, X_raw: list, y_bpm: np.ndarray, fs: float):
        """
        X_raw: List of 1D filtered CSI amplitudes (breathing signals)
        y_bpm: True breathing rates (breaths per minute)
        """
        X_feat = np.array([self.extract_spectral_features(x, fs) for x in X_raw])
        X_scaled = self.scaler.fit_transform(X_feat)
        self.model.fit(X_scaled, y_bpm)

    def predict(self, csi_amplitude_1d: np.ndarray, fs: float) -> float:
        feat = self.extract_spectral_features(csi_amplitude_1d, fs).reshape(1, -1)
        # Fallback to FFT peak if features are completely zero
        if np.all(feat == 0):
            return 15.0 # Default normal breathing
        feat_scaled = self.scaler.transform(feat)
        pred_bpm = float(self.model.predict(feat_scaled)[0])
        # Bound predicted breathing rate to a normal range (8 - 30)
        return clip_value(pred_bpm, 8.0, 30.0)

    def save(self, filepath: str):
        joblib.dump({"model": self.model, "scaler": self.scaler}, filepath)

    def load(self, filepath: str):
        data = joblib.load(filepath)
        self.model = data["model"]
        self.scaler = data["scaler"]


class FallDetector:
    """Detects falls from windows of CSI amplitude features."""
    def __init__(self):
        self.model = RandomForestClassifier(n_estimators=120, random_state=42)
        self.scaler = StandardScaler()

    def extract_fall_features(self, csi_window: np.ndarray) -> np.ndarray:
        """
        Extracts temporal features relevant to falls (sudden motion changes).
        csi_window: shape (window_len, subcarriers)
        """
        # Amplitude energy
        energy = np.sum(csi_window**2, axis=1)
        # Compute first derivative of energy (velocity of change)
        energy_diff = np.diff(energy)
        
        max_energy_diff = np.max(energy_diff) if len(energy_diff) > 0 else 0
        min_energy_diff = np.min(energy_diff) if len(energy_diff) > 0 else 0
        std_energy_diff = np.std(energy_diff) if len(energy_diff) > 0 else 0
        
        # Calculate standard deviation in first and second half of the window
        half = len(csi_window) // 2
        std_first_half = np.mean(np.std(csi_window[:half], axis=0))
        std_second_half = np.mean(np.std(csi_window[half:], axis=0))
        
        # Fall characteristic: massive variance in first half, quiet in second half (lying still)
        ratio = (std_first_half + 1e-5) / (std_second_half + 1e-5)
        
        return np.array([
            np.max(energy),
            np.std(energy),
            max_energy_diff,
            min_energy_diff,
            std_energy_diff,
            std_first_half,
            std_second_half,
            ratio
        ])

    def train(self, X_raw: list, y: np.ndarray):
        """
        y: 0 for normal movement, 1 for Fall
        """
        X_feat = np.array([self.extract_fall_features(x) for x in X_raw])
        X_scaled = self.scaler.fit_transform(X_feat)
        self.model.fit(X_scaled, y)

    def predict(self, csi_window: np.ndarray) -> int:
        feat = self.extract_fall_features(csi_window).reshape(1, -1)
        feat_scaled = self.scaler.transform(feat)
        return int(self.model.predict(feat_scaled)[0])

    def save(self, filepath: str):
        joblib.dump({"model": self.model, "scaler": self.scaler}, filepath)

    def load(self, filepath: str):
        data = joblib.load(filepath)
        self.model = data["model"]
        self.scaler = data["scaler"]


class AnomalyDetector:
    """Unsupervised Isolation Forest to detect anomalies in activity patterns."""
    def __init__(self):
        self.model = IsolationForest(contamination=0.05, random_state=42)
        self.scaler = StandardScaler()

    def extract_features(self, csi_window: np.ndarray) -> np.ndarray:
        # Simple summary features
        mean_var = np.mean(np.var(csi_window, axis=0))
        max_val = np.max(csi_window)
        min_val = np.min(csi_window)
        return np.array([mean_var, max_val, min_val, max_val - min_val])

    def train(self, X_raw: list):
        X_feat = np.array([self.extract_features(x) for x in X_raw])
        X_scaled = self.scaler.fit_transform(X_feat)
        self.model.fit(X_scaled)

    def predict_anomaly(self, csi_window: np.ndarray) -> int:
        """Returns 1 if anomalous, 0 if normal."""
        feat = self.extract_features(csi_window).reshape(1, -1)
        feat_scaled = self.scaler.transform(feat)
        pred = self.model.predict(feat_scaled)[0] # Returns -1 for anomaly, 1 for normal
        return 1 if pred == -1 else 0

    def save(self, filepath: str):
        joblib.dump({"model": self.model, "scaler": self.scaler}, filepath)

    def load(self, filepath: str):
        data = joblib.load(filepath)
        self.model = data["model"]
        self.scaler = data["scaler"]


class SignalQualityPredictor:
    """Predicts Signal Quality metrics (0 to 100)."""
    def __init__(self):
        self.model = RandomForestRegressor(n_estimators=50, random_state=42)
        self.scaler = StandardScaler()

    def extract_features(self, rssi: float, noise_floor: float, csi_window: np.ndarray) -> np.ndarray:
        # Correlated subcarriers means stable signal, high variance means noise
        subcarrier_vars = np.var(csi_window, axis=0)
        mean_var = np.mean(subcarrier_vars)
        snr = rssi - noise_floor
        
        # Calculate subcarrier correlation matrix
        corr = np.corrcoef(csi_window.T)
        mean_corr = np.nanmean(corr) if not np.isnan(np.nanmean(corr)) else 1.0
        
        return np.array([rssi, noise_floor, snr, mean_var, mean_corr])

    def train(self, X_raw: list, y_scores: np.ndarray):
        """
        X_raw: list of tuples (rssi, noise_floor, csi_window)
        y_scores: float array of quality scores (0 - 100)
        """
        X_feat = np.array([self.extract_features(rssi, nf, win) for rssi, nf, win in X_raw])
        X_scaled = self.scaler.fit_transform(X_feat)
        self.model.fit(X_scaled, y_scores)

    def predict(self, rssi: float, noise_floor: float, csi_window: np.ndarray) -> float:
        feat = self.extract_features(rssi, noise_floor, csi_window).reshape(1, -1)
        feat_scaled = self.scaler.transform(feat)
        pred = float(self.model.predict(feat_scaled)[0])
        return clip_value(pred, 0.0, 100.0)

    def save(self, filepath: str):
        joblib.dump({"model": self.model, "scaler": self.scaler}, filepath)

    def load(self, filepath: str):
        data = joblib.load(filepath)
        self.model = data["model"]
        self.scaler = data["scaler"]


def clip_value(val: float, min_v: float, max_v: float) -> float:
    return max(min_v, min(max_v, val))
