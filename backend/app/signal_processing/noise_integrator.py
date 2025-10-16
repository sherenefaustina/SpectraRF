import numpy as np
from typing import List, Dict, Tuple
from datetime import datetime


class NoiseIntegrator:
    """
    Converts RSSI measurements from real wireless signals into noise profiles
    for use in RF transceiver simulation
    """
    
    def __init__(self):
        """Initialize noise integrator"""
        self.rssi_history = []
    
    def rssi_to_snr(self, rssi_dbm: float, noise_floor_dbm: float = -90) -> float:
        """
        Convert RSSI to SNR
        
        Args:
            rssi_dbm: Received Signal Strength Indicator in dBm
            noise_floor_dbm: Noise floor level in dBm (typical: -90 to -100 dBm)
        
        Returns:
            SNR in dB
        """
        snr_db = rssi_dbm - noise_floor_dbm
        return max(0, snr_db)  # SNR cannot be negative
    
    def rssi_to_noise_power(self, rssi_dbm: float, signal_power: float = 1.0) -> float:
        """
        Calculate noise power from RSSI
        
        Args:
            rssi_dbm: RSSI in dBm
            signal_power: Reference signal power (linear scale)
        
        Returns:
            Noise power (linear scale)
        """
        # Estimate SNR from RSSI
        snr_db = self.rssi_to_snr(rssi_dbm)
        
        # Convert SNR to linear scale
        snr_linear = 10 ** (snr_db / 10)
        
        # Calculate noise power
        noise_power = signal_power / snr_linear
        
        return noise_power
    
    def create_noise_profile(self, rssi_samples: List[float]) -> Dict:
        """
        Create noise profile from RSSI time series
        
        Args:
            rssi_samples: List of RSSI measurements in dBm
        
        Returns:
            Dictionary with noise characteristics
        """
        if not rssi_samples:
            return self._default_noise_profile()
        
        rssi_array = np.array(rssi_samples)
        
        # Calculate statistics
        mean_rssi = np.mean(rssi_array)
        std_rssi = np.std(rssi_array)
        min_rssi = np.min(rssi_array)
        max_rssi = np.max(rssi_array)
        
        # Convert to SNR
        mean_snr = self.rssi_to_snr(mean_rssi)
        
        # Calculate noise variance from RSSI variance
        noise_variance = self._rssi_variance_to_noise_variance(std_rssi)
        
        # Detect interference patterns
        interference_detected = self._detect_interference(rssi_array)
        
        # Calculate fading characteristics
        fading_depth = max_rssi - min_rssi
        fading_rate = self._estimate_fading_rate(rssi_array)
        
        profile = {
            'mean_rssi_dbm': float(mean_rssi),
            'std_rssi_db': float(std_rssi),
            'min_rssi_dbm': float(min_rssi),
            'max_rssi_dbm': float(max_rssi),
            'mean_snr_db': float(mean_snr),
            'noise_variance': float(noise_variance),
            'fading_depth_db': float(fading_depth),
            'fading_rate_hz': float(fading_rate),
            'interference_detected': interference_detected,
            'num_samples': len(rssi_samples),
            'recommended_noise_level': float(noise_variance)
        }
        
        return profile
    
    def generate_noise_from_rssi(
        self,
        rssi_samples: List[float],
        duration: float,
        sample_rate: int = 44100
    ) -> np.ndarray:
        """
        Generate time-varying noise based on RSSI measurements
        
        Args:
            rssi_samples: List of RSSI measurements
            duration: Duration of noise signal in seconds
            sample_rate: Sample rate in Hz
        
        Returns:
            Time-varying noise signal
        """
        num_samples = int(duration * sample_rate)
        
        if not rssi_samples:
            # Generate default white noise
            return np.random.randn(num_samples) * 0.1
        
        # Create noise profile
        profile = self.create_noise_profile(rssi_samples)
        
        # Interpolate RSSI values to match signal duration
        rssi_array = np.array(rssi_samples)
        rssi_time_indices = np.linspace(0, num_samples-1, len(rssi_array))
        signal_time_indices = np.arange(num_samples)
        
        # Interpolate RSSI
        rssi_interpolated = np.interp(signal_time_indices, rssi_time_indices, rssi_array)
        
        # Convert each RSSI value to noise power
        noise_powers = np.array([
            self.rssi_to_noise_power(rssi) for rssi in rssi_interpolated
        ])
        
        # Generate white noise
        white_noise = np.random.randn(num_samples)
        
        # Scale noise by time-varying power
        time_varying_noise = white_noise * np.sqrt(noise_powers)
        
        # Add fading if detected
        if profile['fading_depth_db'] > 10:
            fading_envelope = self._generate_fading_envelope(
                num_samples,
                profile['fading_rate_hz'],
                sample_rate
            )
            time_varying_noise *= fading_envelope
        
        return time_varying_noise
    
    def _rssi_variance_to_noise_variance(self, rssi_std: float) -> float:
        """
        Convert RSSI variance to noise power variance
        
        Args:
            rssi_std: Standard deviation of RSSI in dB
        
        Returns:
            Noise variance in linear scale
        """
        # Empirical relationship
        # Higher RSSI variance indicates more noise/interference
        noise_variance = (rssi_std / 10) ** 2
        return max(0.01, min(1.0, noise_variance))
    
    def _detect_interference(self, rssi_array: np.ndarray, threshold: float = 5.0) -> bool:
        """
        Detect if interference is present based on RSSI patterns
        
        Args:
            rssi_array: Array of RSSI measurements
            threshold: Detection threshold in dB
        
        Returns:
            True if interference detected
        """
        if len(rssi_array) < 10:
            return False
        
        # Calculate rate of change
        diff = np.abs(np.diff(rssi_array))
        
        # If there are sudden large changes, likely interference
        sudden_changes = np.sum(diff > threshold)
        
        return sudden_changes > len(rssi_array) * 0.1
    
    def _estimate_fading_rate(self, rssi_array: np.ndarray) -> float:
        """
        Estimate fading rate from RSSI time series
        
        Args:
            rssi_array: Array of RSSI measurements
        
        Returns:
            Estimated fading rate in Hz
        """
        if len(rssi_array) < 10:
            return 0.0
        
        # Compute autocorrelation
        rssi_normalized = rssi_array - np.mean(rssi_array)
        autocorr = np.correlate(rssi_normalized, rssi_normalized, mode='full')
        autocorr = autocorr[len(autocorr)//2:]
        autocorr = autocorr / autocorr[0]
        
        # Find first zero crossing
        zero_crossings = np.where(np.diff(np.sign(autocorr)))[0]
        
        if len(zero_crossings) > 0:
            # Estimate period
            period_samples = zero_crossings[0]
            
            # Assume RSSI samples are taken every 2 seconds (typical scan interval)
            sample_interval = 2.0
            period_seconds = period_samples * sample_interval
            
            if period_seconds > 0:
                fading_rate = 1 / period_seconds
                return min(fading_rate, 50.0)  # Cap at 50 Hz
        
        return 0.0
    
    def _generate_fading_envelope(
        self,
        num_samples: int,
        fading_rate: float,
        sample_rate: int
    ) -> np.ndarray:
        """
        Generate Rayleigh fading envelope
        
        Args:
            num_samples: Number of samples
            fading_rate: Fading rate in Hz
            sample_rate: Sample rate
        
        Returns:
            Fading envelope
        """
        from scipy import signal
        
        # Generate complex Gaussian random process
        i = np.random.randn(num_samples)
        q = np.random.randn(num_samples)
        
        # Low-pass filter to create correlated fading
        if fading_rate > 0:
            cutoff = min(fading_rate, sample_rate / 4)
            sos = signal.butter(4, cutoff, btype='low', fs=sample_rate, output='sos')
            i = signal.sosfilt(sos, i)
            q = signal.sosfilt(sos, q)
        
        # Rayleigh envelope
        envelope = np.sqrt(i**2 + q**2)
        
        # Normalize
        envelope = envelope / np.sqrt(np.mean(envelope**2))
        
        return envelope
    
    def _default_noise_profile(self) -> Dict:
        """
        Return default noise profile when no RSSI data available
        
        Returns:
            Default noise profile dictionary
        """
        return {
            'mean_rssi_dbm': -70.0,
            'std_rssi_db': 5.0,
            'min_rssi_dbm': -80.0,
            'max_rssi_dbm': -60.0,
            'mean_snr_db': 20.0,
            'noise_variance': 0.1,
            'fading_depth_db': 10.0,
            'fading_rate_hz': 1.0,
            'interference_detected': False,
            'num_samples': 0,
            'recommended_noise_level': 0.1
        }
    
    def analyze_channel_quality(self, rssi_samples: List[float]) -> Dict:
        """
        Comprehensive channel quality analysis
        
        Args:
            rssi_samples: List of RSSI measurements
        
        Returns:
            Channel quality metrics
        """
        if not rssi_samples:
            return {'quality': 'unknown', 'score': 0}
        
        profile = self.create_noise_profile(rssi_samples)
        
        # Calculate quality score (0-100)
        # Based on mean RSSI, stability (low variance), and lack of interference
        
        rssi_score = min(100, max(0, (profile['mean_rssi_dbm'] + 100) * 2))
        stability_score = max(0, 100 - profile['std_rssi_db'] * 10)
        interference_penalty = -20 if profile['interference_detected'] else 0
        
        total_score = (rssi_score * 0.5 + stability_score * 0.5 + interference_penalty)
        total_score = max(0, min(100, total_score))
        
        # Categorize quality
        if total_score >= 80:
            quality = 'excellent'
        elif total_score >= 60:
            quality = 'good'
        elif total_score >= 40:
            quality = 'fair'
        elif total_score >= 20:
            quality = 'poor'
        else:
            quality = 'very_poor'
        
        return {
            'quality': quality,
            'score': float(total_score),
            'rssi_component': float(rssi_score),
            'stability_component': float(stability_score),
            'profile': profile
        }
    
    def add_rssi_sample(self, rssi: float, timestamp: datetime = None):
        """
        Add RSSI sample to history
        
        Args:
            rssi: RSSI value in dBm
            timestamp: Timestamp of measurement
        """
        if timestamp is None:
            timestamp = datetime.utcnow()
        
        self.rssi_history.append({
            'rssi': rssi,
            'timestamp': timestamp
        })
        
        # Keep only last 1000 samples
        if len(self.rssi_history) > 1000:
            self.rssi_history = self.rssi_history[-1000:]
    
    def get_recent_rssi(self, duration_seconds: float = 60) -> List[float]:
        """
        Get recent RSSI samples within time window
        
        Args:
            duration_seconds: Time window in seconds
        
        Returns:
            List of recent RSSI values
        """
        if not self.rssi_history:
            return []
        
        cutoff_time = datetime.utcnow()
        from datetime import timedelta
        cutoff_time -= timedelta(seconds=duration_seconds)
        
        recent = [
            sample['rssi']
            for sample in self.rssi_history
            if sample['timestamp'] >= cutoff_time
        ]
        
        return recent