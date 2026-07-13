# Removed pytest import
import numpy as np
import sys
import os

# Add backend path to resolve local imports
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend", "app")))
from pipeline import CSISignalProcessor

def test_extract_amplitude_and_phase():
    # Make a mock 64 subcarriers flat structured complex IQ sequence
    # shape: (64, 2)
    mock_csi = np.ones((64, 2)) * 3.0
    mock_csi[:, 1] = 4.0 # Q = 4.0, I = 3.0
    
    amp, phase = CSISignalProcessor.extract_amplitude_and_phase(mock_csi)
    
    # Amplitude: sqrt(3^2 + 4^2) = 5
    assert np.allclose(amp, 5.0)
    # Phase: arctan2(4, 3) approx 0.927
    assert np.allclose(phase, np.arctan2(4, 3))

def test_hampel_filter():
    data = np.array([10.0, 10.1, 10.2, 50.0, 10.0, 9.9, 10.1]) # 50.0 is outlier
    filtered = CSISignalProcessor.hampel_filter(data, window_size=5, n_sigmas=2.0)
    
    assert filtered[3] < 15.0 # Outlier should be replaced with rolling median
    assert filtered[0] == 10.0 # Standard values should remain untouched
