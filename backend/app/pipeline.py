import numpy as np
from scipy.signal import butter, filtfilt, savgol_filter
from typing import Tuple, Optional, List

class CSISignalProcessor:
    """Layer 3: Digital Signal Processing Pipeline for CSI Amplitude & Phase."""
    
    @staticmethod
    def extract_amplitude_and_phase(raw_csi: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """
        Extracts amplitude and raw phase from complex CSI.
        raw_csi: Complex array or structured array of alternating I/Q values.
        If raw_csi is shape (subcarriers * 2,) or (subcarriers, 2), convert to complex.
        """
        # If raw_csi is flat array of (I, Q, I, Q...), reshape it
        if raw_csi.ndim == 1:
            raw_csi = raw_csi.reshape(-1, 2)
            
        I = raw_csi[:, 0].astype(float)
        Q = raw_csi[:, 1].astype(float)
        
        amplitude = np.sqrt(I**2 + Q**2)
        phase = np.arctan2(Q, I)
        
        return amplitude, phase

    @staticmethod
    def hampel_filter(data: np.ndarray, window_size: int = 7, n_sigmas: float = 3.0) -> np.ndarray:
        """
        Hampel Filter for outlier removal.
        Replaces outliers with the rolling median.
        """
        n = len(data)
        output = data.copy()
        k = window_size // 2
        
        for i in range(n):
            start = max(0, i - k)
            end = min(n, i + k + 1)
            window = data[start:end]
            
            median = np.median(window)
            # Median Absolute Deviation (MAD)
            mad = np.median(np.abs(window - median))
            threshold = n_sigmas * 1.4826 * mad
            
            if np.abs(data[i] - median) > threshold:
                output[i] = median
                
        return output

    @staticmethod
    def calibrate_phase(phase: np.ndarray) -> np.ndarray:
        """
        Phase Calibration to remove CFO and SCO.
        Uses linear regression to remove phase slope and intercept.
        """
        n_subcarriers = len(phase)
        subcarrier_indices = np.arange(n_subcarriers)
        
        # Linear fit across subcarriers
        A = np.vstack([subcarrier_indices, np.ones(n_subcarriers)]).T
        slope, intercept = np.linalg.lstsq(A, phase, rcond=None)[0]
        
        # Subtract the linear trend
        calibrated = phase - (slope * subcarrier_indices + intercept)
        return calibrated

    @staticmethod
    def butter_bandpass_filter(data: np.ndarray, lowcut: float = 0.1, highcut: float = 0.6, fs: float = 10.0, order: int = 4) -> np.ndarray:
        """
        Butterworth bandpass filter to isolate the respiration band (6 - 36 breaths per minute).
        """
        nyq = 0.5 * fs
        low = lowcut / nyq
        high = highcut / nyq
        
        # Ensure we stay within Nyquist limit
        low = max(0.01, min(0.99, low))
        high = max(0.01, min(0.99, high))
        
        b, a = butter(order, [low, high], btype='band')
        
        # Use filtfilt to avoid phase shift (zero-phase filtering)
        # If data is too short, fallback to simpler noise reduction or pad
        if len(data) <= 3 * max(len(a), len(b)):
            return data # not enough samples to filter
            
        return filtfilt(b, a, data, axis=0)

    @staticmethod
    def reduce_noise_savgol(data: np.ndarray, window_length: int = 11, polyorder: int = 2) -> np.ndarray:
        """
        Savitzky-Golay filter for smooth curve extraction (noise reduction).
        """
        if len(data) < window_length:
            # adjust window length if data is too small
            window_length = len(data) | 1 # must be odd
            if window_length < 3:
                return data
        return savgol_filter(data, window_length, polyorder)


class CSIFrameParser:
    """Layer 4: Parsing incoming raw bytes from ESP32-S3 Serial into CSI structures."""
    def __init__(self):
        self.buffer = bytearray()
        
    def feed_bytes(self, data: bytes) -> List[dict]:
        """
        Feeds serial bytes, parses frames and returns list of parsed CSI packets.
        Format:
        [0xAA, 0xBB] (2 bytes)
        [seq_num] (4 bytes)
        [rssi] (1 byte, signed int8)
        [noise_floor] (1 byte, signed int8)
        [csi_len] (2 bytes, uint16)
        [csi_payload] (csi_len bytes, alternating I/Q)
        [0xCC, 0xDD] (2 bytes)
        """
        self.buffer.extend(data)
        parsed_frames = []
        
        while len(self.buffer) >= 12: # Min size: Magic(2) + seq(4) + rssi(1) + nf(1) + len(2) + payload(0) + footer(2)
            # Find magic header
            magic_idx = self.buffer.find(b'\xAA\xBB')
            if magic_idx == -1:
                # Keep last byte in case it's 0xAA
                if len(self.buffer) > 0:
                    last_byte = self.buffer[-1:]
                    self.buffer.clear()
                    if last_byte == b'\xAA':
                        self.buffer.extend(last_byte)
                break
                
            if magic_idx > 0:
                # Discard corrupted leading bytes
                self.buffer = self.buffer[magic_idx:]
                
            if len(self.buffer) < 10:
                break # Wait for more bytes to read length
                
            # Extract CSI length
            csi_len = int.from_bytes(self.buffer[8:10], byteorder='little')
            total_frame_len = 10 + csi_len + 2
            
            if len(self.buffer) < total_frame_len:
                break # Frame incomplete, wait for more data
                
            # Verify footer
            footer = self.buffer[10 + csi_len : total_frame_len]
            if footer != b'\xCC\xDD':
                # Corrupted frame structure: delete magic byte and try again
                self.buffer = self.buffer[2:]
                continue
                
            # Extract fields
            seq = int.from_bytes(self.buffer[2:6], byteorder='little')
            rssi = int.from_bytes(self.buffer[6:7], byteorder='little', signed=True)
            noise_floor = int.from_bytes(self.buffer[7:8], byteorder='little', signed=True)
            
            payload = self.buffer[10 : 10 + csi_len]
            raw_csi = np.frombuffer(payload, dtype=np.int8)
            
            # Remove this frame from internal buffer
            self.buffer = self.buffer[total_frame_len:]
            
            parsed_frames.append({
                "seq": seq,
                "rssi": rssi,
                "noise_floor": noise_floor,
                "raw_csi": raw_csi
            })
            
        return parsed_frames
