import numpy as np
import os
import joblib
from ml_models import (
    PresenceClassifier,
    RespirationEstimator,
    FallDetector,
    AnomalyDetector,
    SignalQualityPredictor
)

def generate_synthetic_data():
    np.random.seed(42)
    subcarriers = 64
    window_len = 100 # ~10 seconds at 10Hz sampling rate
    fs = 10.0 # 10 Hz sampling rate

    # --- 1. Presence Data ---
    # Present (1): contains breathing (sine wave) + body movements (higher variance)
    # Absent (0): static noise (very low variance)
    X_presence = []
    y_presence = []
    
    for _ in range(100):
        # Absent (0)
        noise = np.random.normal(0, 0.05, (window_len, subcarriers))
        X_presence.append(noise)
        y_presence.append(0)
        
        # Present (1)
        breathing_freq = np.random.uniform(0.15, 0.35) # 9 to 21 breaths per min
        t = np.arange(window_len) / fs
        # Make a breathing pattern
        breathing = 0.5 * np.sin(2 * np.pi * breathing_freq * t)[:, np.newaxis]
        noise = np.random.normal(0, 0.15, (window_len, subcarriers))
        # Add random movement spike
        movement = np.zeros((window_len, subcarriers))
        if np.random.rand() > 0.5:
            idx = np.random.randint(20, 80)
            movement[idx:idx+10, :] += np.random.normal(0, 1.5, (10, subcarriers))
        
        X_presence.append(breathing + noise + movement)
        y_presence.append(1)

    # --- 2. Respiration Data ---
    # We train the RespirationEstimator on 1D signals
    X_resp = []
    y_resp = []
    
    for _ in range(150):
        target_bpm = np.random.uniform(10.0, 24.0)
        freq = target_bpm / 60.0
        t = np.arange(window_len) / fs
        # base sine wave representing breathing
        clean_sine = 0.8 * np.sin(2 * np.pi * freq * t)
        # random phase drift and noise
        noise = np.random.normal(0, 0.15, window_len)
        signal = clean_sine + noise
        
        X_resp.append(signal)
        y_resp.append(target_bpm)

    # --- 3. Fall Data ---
    # Fall (1): massive spike in energy in the middle, then very low variance (motionless)
    # Normal activity (0): steady variance or minor spikes, no long motionless flatline
    X_fall = []
    y_fall = []
    
    for _ in range(100):
        # Normal Activity (0)
        # Walking/sitting down: moderate movements
        base = np.random.normal(0, 0.1, (window_len, subcarriers))
        # Add random movements
        for _ in range(np.random.randint(1, 4)):
            start = np.random.randint(0, window_len - 15)
            base[start:start+15] += np.random.normal(0, 0.4, (15, subcarriers))
        X_fall.append(base)
        y_fall.append(0)

        # Fall Event (1)
        # Normal first 30 frames, huge spike at 30-40 frames, then dead silent (variance near 0) at 40-100
        fall_window = np.random.normal(0, 0.05, (window_len, subcarriers))
        # Walking first
        fall_window[:30] += np.random.normal(0, 0.2, (30, subcarriers))
        # High impact spike (the fall)
        fall_window[30:40] += np.random.normal(0, 3.5, (10, subcarriers))
        # Lying still (unconscious / post-fall)
        fall_window[40:] += np.random.normal(0, 0.02, (60, subcarriers))
        X_fall.append(fall_window)
        y_fall.append(1)

    # --- 4. Anomaly Detection Data ---
    # Normal data: combinations of empty rooms, breathing, normal movements
    X_anomaly = []
    for _ in range(200):
        noise = np.random.normal(0, 0.08, (window_len, subcarriers))
        if np.random.rand() > 0.3:
            # Add normal movements
            start = np.random.randint(10, 80)
            noise[start:start+10] += np.random.normal(0, 0.5, (10, subcarriers))
        X_anomaly.append(noise)

    # --- 5. Signal Quality Data ---
    # Generate mapping from rssi, noise_floor, and window variance to signal score
    X_sq = []
    y_sq = []
    for _ in range(150):
        rssi = np.random.uniform(-90.0, -30.0)
        noise_floor = np.random.uniform(-100.0, -90.0)
        win_var = np.random.uniform(0.01, 2.0)
        
        # Determine score
        snr = rssi - noise_floor
        # High SNR and moderate/low window variance -> high quality
        # Low SNR or extreme window variance -> low quality
        base_score = 100.0
        if snr < 10:
            base_score -= 50
        elif snr < 25:
            base_score -= 20
            
        if win_var > 1.5:
            base_score -= 30
        elif win_var < 0.05:
            # slightly higher score due to stability
            base_score += 5
            
        # Add random factor
        base_score += np.random.normal(0, 5)
        base_score = max(0.0, min(100.0, base_score))
        
        dummy_window = np.random.normal(0, np.sqrt(win_var), (window_len, subcarriers))
        
        X_sq.append((rssi, noise_floor, dummy_window))
        y_sq.append(base_score)

    return (
        (X_presence, np.array(y_presence)),
        (X_resp, np.array(y_resp)),
        (X_fall, np.array(y_fall)),
        X_anomaly,
        (X_sq, np.array(y_sq))
    )

def train_and_save_models(save_dir: str):
    os.makedirs(save_dir, exist_ok=True)
    print("Generating synthetic data...")
    pres_data, resp_data, fall_data, anom_data, sq_data = generate_synthetic_data()

    # 1. Presence Classifier
    print("Training PresenceClassifier...")
    pres_clf = PresenceClassifier()
    pres_clf.train(pres_data[0], pres_data[1])
    pres_clf.save(os.path.join(save_dir, "presence_model.joblib"))

    # 2. Respiration Estimator
    print("Training RespirationEstimator...")
    resp_est = RespirationEstimator()
    resp_est.train(resp_data[0], resp_data[1], fs=10.0)
    resp_est.save(os.path.join(save_dir, "respiration_model.joblib"))

    # 3. Fall Detector
    print("Training FallDetector...")
    fall_det = FallDetector()
    fall_det.train(fall_data[0], fall_data[1])
    fall_det.save(os.path.join(save_dir, "fall_model.joblib"))

    # 4. Anomaly Detector
    print("Training AnomalyDetector...")
    anom_det = AnomalyDetector()
    anom_det.train(anom_data)
    anom_det.save(os.path.join(save_dir, "anomaly_model.joblib"))

    # 5. Signal Quality Predictor
    print("Training SignalQualityPredictor...")
    sq_pred = SignalQualityPredictor()
    sq_pred.train(sq_data[0], sq_data[1])
    sq_pred.save(os.path.join(save_dir, "signal_quality_model.joblib"))

    print("All models trained and saved successfully to:", save_dir)

if __name__ == "__main__":
    # Save inside current ml folder or a dedicated models folder
    train_and_save_models(os.path.join(os.path.dirname(os.path.abspath(__file__)), "models"))
