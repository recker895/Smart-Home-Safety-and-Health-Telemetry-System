# Removed pytest import
import numpy as np
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "ml")))
from ml_models import PresenceClassifier, RespirationEstimator, FallDetector

def test_presence_classifier():
    clf = PresenceClassifier()
    subcarriers = 64
    window_len = 100
    
    # Train data: 2 samples
    # Present (1) vs Absent (0)
    X_train = [
        np.random.normal(0, 0.01, (window_len, subcarriers)),
        np.random.normal(0, 1.5, (window_len, subcarriers))
    ]
    y_train = np.array([0, 1])
    
    clf.train(X_train, y_train)
    
    # Predict on present sample
    pred_absent = clf.predict(np.random.normal(0, 0.01, (window_len, subcarriers)))
    pred_present = clf.predict(np.random.normal(0, 1.8, (window_len, subcarriers)))
    
    assert pred_absent == 0
    assert pred_present == 1

def test_fall_detector():
    det = FallDetector()
    subcarriers = 64
    window_len = 100
    
    # Normal activity vs Fall event
    normal_act = np.random.normal(0, 0.1, (window_len, subcarriers))
    
    fall_act = np.random.normal(0, 0.05, (window_len, subcarriers))
    fall_act[30:40] += np.random.normal(0, 4.0, (10, subcarriers)) # high impact
    
    X_train = [normal_act, fall_act]
    y_train = np.array([0, 1])
    
    det.train(X_train, y_train)
    
    pred_normal = det.predict(np.random.normal(0, 0.1, (window_len, subcarriers)))
    pred_fall = det.predict(fall_act)
    
    assert pred_normal == 0
    assert pred_fall == 1
