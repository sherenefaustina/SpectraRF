import numpy as np
from scipy import signal
from typing import Tuple, Optional
import warnings
warnings.filterwarnings('ignore')


class Demodulator:
    """
    RF Signal Demodulator supporting AM and FM demodulation
    """
    
    def __init__(self, sample_rate: int = 44100):
        """
        Initialize demodulator
        
        Args:
            sample_rate: Sampling rate in Hz (default 44100 for audio)
        """
        self.sample_rate = sample_rate
    
    def amplitude_demodulation(
        self,
        modulated_signal: np.ndarray,
        carrier_freq: float,
        filter_cutoff: Optional[float] = None
    ) -> np.ndarray:
        """
        Perform Amplitude Demodulation (AM)
        
        Args:
            modulated_signal: Received AM signal
            carrier_freq: Carrier frequency in Hz
            filter_cutoff: Low-pass filter cutoff frequency (default: carrier_freq/10)
        
        Returns:
            Demodulated message signal
        """
        # Envelope detection method
        
        # Method 1: Hilbert transform (most accurate)
        analytic_signal = signal.hilbert(modulated_signal)
        envelope = np.abs(analytic_signal)
        
        # Remove DC component
        demodulated = envelope - np.mean(envelope)
        
        # Low-pass filter to remove high-frequency components
        if filter_cutoff is None:
            filter_cutoff = carrier_freq / 10
        
        demodulated = self._apply_lowpass_filter(demodulated, filter_cutoff)
        
        # Normalize
        if np.max(np.abs(demodulated)) > 0:
            demodulated = demodulated / np.max(np.abs(demodulated))
        
        return demodulated
    
    def frequency_demodulation(
        self,
        modulated_signal: np.ndarray,
        carrier_freq: float,
        filter_cutoff: Optional[float] = None
    ) -> np.ndarray:
        """
        Perform Frequency Demodulation (FM)
        
        Args:
            modulated_signal: Received FM signal
            carrier_freq: Carrier frequency in Hz
            filter_cutoff: Low-pass filter cutoff frequency
        
        Returns:
            Demodulated message signal
        """
        # Phase differentiation method
        
        # Convert to analytic signal using Hilbert transform
        analytic_signal = signal.hilbert(modulated_signal)
        
        # Calculate instantaneous phase
        instantaneous_phase = np.unwrap(np.angle(analytic_signal))
        
        # Differentiate phase to get instantaneous frequency
        instantaneous_freq = np.diff(instantaneous_phase) * self.sample_rate / (2 * np.pi)
        
        # Pad to match original length
        instantaneous_freq = np.append(instantaneous_freq, instantaneous_freq[-1])
        
        # Remove carrier frequency to get message signal
        demodulated = instantaneous_freq - carrier_freq
        
        # Low-pass filter
        if filter_cutoff is None:
            filter_cutoff = carrier_freq / 5
        
        demodulated = self._apply_lowpass_filter(demodulated, filter_cutoff)
        
        # Normalize
        if np.max(np.abs(demodulated)) > 0:
            demodulated = demodulated / np.max(np.abs(demodulated))
        
        return demodulated
    
    def quadrature_demodulation(
        self,
        modulated_signal: np.ndarray,
        carrier_freq: float
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Perform Quadrature Demodulation for QAM signals
        
        Args:
            modulated_signal: Received QAM signal
            carrier_freq: Carrier frequency in Hz
        
        Returns:
            Tuple of (I_component, Q_component)
        """
        # Create time array
        duration = len(modulated_signal) / self.sample_rate
        t = np.linspace(0, duration, len(modulated_signal), endpoint=False)
        
        # Generate local oscillator signals (in-phase and quadrature)
        lo_i = 2 * np.cos(2 * np.pi * carrier_freq * t)
        lo_q = -2 * np.sin(2 * np.pi * carrier_freq * t)
        
        # Mix with local oscillators
        i_mixed = modulated_signal * lo_i
        q_mixed = modulated_signal * lo_q
        
        # Low-pass filter to extract baseband components
        filter_cutoff = carrier_freq / 10
        i_component = self._apply_lowpass_filter(i_mixed, filter_cutoff)
        q_component = self._apply_lowpass_filter(q_mixed, filter_cutoff)
        
        return i_component, q_component
    
    def envelope_detector(self, signal_input: np.ndarray) -> np.ndarray:
        """
        Simple envelope detector using rectification and filtering
        
        Args:
            signal_input: Input signal
        
        Returns:
            Envelope of the signal
        """
        # Full-wave rectification
        rectified = np.abs(signal_input)
        
        # Low-pass filter (simple moving average)
        window_size = int(self.sample_rate / 1000)  # 1ms window
        if window_size < 1:
            window_size = 1
        
        envelope = np.convolve(rectified, np.ones(window_size)/window_size, mode='same')
        
        return envelope
    
    def phase_demodulation(
        self,
        modulated_signal: np.ndarray,
        carrier_freq: float
    ) -> np.ndarray:
        """
        Perform Phase Demodulation (PM)
        
        Args:
            modulated_signal: Received PM signal
            carrier_freq: Carrier frequency in Hz
        
        Returns:
            Demodulated message signal
        """
        # Convert to analytic signal
        analytic_signal = signal.hilbert(modulated_signal)
        
        # Extract instantaneous phase
        instantaneous_phase = np.unwrap(np.angle(analytic_signal))
        
        # Create expected carrier phase
        duration = len(modulated_signal) / self.sample_rate
        t = np.linspace(0, duration, len(modulated_signal), endpoint=False)
        carrier_phase = 2 * np.pi * carrier_freq * t
        
        # Subtract carrier phase to get message
        demodulated = instantaneous_phase - carrier_phase
        
        # Low-pass filter
        filter_cutoff = carrier_freq / 10
        demodulated = self._apply_lowpass_filter(demodulated, filter_cutoff)
        
        # Normalize
        if np.max(np.abs(demodulated)) > 0:
            demodulated = demodulated / np.max(np.abs(demodulated))
        
        return demodulated
    
    def coherent_demodulation(
        self,
        modulated_signal: np.ndarray,
        carrier_freq: float,
        carrier_phase: float = 0.0
    ) -> np.ndarray:
        """
        Coherent (synchronous) demodulation
        Requires precise carrier frequency and phase
        
        Args:
            modulated_signal: Received signal
            carrier_freq: Carrier frequency in Hz
            carrier_phase: Carrier phase in radians
        
        Returns:
            Demodulated signal
        """
        # Generate local carrier
        duration = len(modulated_signal) / self.sample_rate
        t = np.linspace(0, duration, len(modulated_signal), endpoint=False)
        local_carrier = 2 * np.cos(2 * np.pi * carrier_freq * t + carrier_phase)
        
        # Multiply with local carrier
        mixed = modulated_signal * local_carrier
        
        # Low-pass filter
        filter_cutoff = carrier_freq / 10
        demodulated = self._apply_lowpass_filter(mixed, filter_cutoff)
        
        # Normalize
        if np.max(np.abs(demodulated)) > 0:
            demodulated = demodulated / np.max(np.abs(demodulated))
        
        return demodulated
    
    def _apply_lowpass_filter(
        self,
        signal_input: np.ndarray,
        cutoff_freq: float,
        order: int = 5
    ) -> np.ndarray:
        """
        Apply Butterworth low-pass filter
        
        Args:
            signal_input: Input signal
            cutoff_freq: Cutoff frequency in Hz
            order: Filter order (default 5)
        
        Returns:
            Filtered signal
        """
        # Ensure cutoff frequency is valid (less than Nyquist frequency)
        nyquist = self.sample_rate / 2
        if cutoff_freq >= nyquist:
            cutoff_freq = nyquist * 0.95
        
        # Design Butterworth filter
        sos = signal.butter(order, cutoff_freq, btype='low', fs=self.sample_rate, output='sos')
        
        # Apply filter (using second-order sections for numerical stability)
        filtered = signal.sosfilt(sos, signal_input)
        
        return filtered
    
    def _apply_highpass_filter(
        self,
        signal_input: np.ndarray,
        cutoff_freq: float,
        order: int = 5
    ) -> np.ndarray:
        """
        Apply Butterworth high-pass filter
        
        Args:
            signal_input: Input signal
            cutoff_freq: Cutoff frequency in Hz
            order: Filter order
        
        Returns:
            Filtered signal
        """
        nyquist = self.sample_rate / 2
        if cutoff_freq >= nyquist:
            cutoff_freq = nyquist * 0.95
        
        sos = signal.butter(order, cutoff_freq, btype='high', fs=self.sample_rate, output='sos')
        filtered = signal.sosfilt(sos, signal_input)
        
        return filtered
    
    def _apply_bandpass_filter(
        self,
        signal_input: np.ndarray,
        low_freq: float,
        high_freq: float,
        order: int = 5
    ) -> np.ndarray:
        """
        Apply Butterworth band-pass filter
        
        Args:
            signal_input: Input signal
            low_freq: Lower cutoff frequency in Hz
            high_freq: Upper cutoff frequency in Hz
            order: Filter order
        
        Returns:
            Filtered signal
        """
        nyquist = self.sample_rate / 2
        if high_freq >= nyquist:
            high_freq = nyquist * 0.95
        
        sos = signal.butter(order, [low_freq, high_freq], btype='band', fs=self.sample_rate, output='sos')
        filtered = signal.sosfilt(sos, signal_input)
        
        return filtered
    
    def calculate_snr(
        self,
        original_signal: np.ndarray,
        demodulated_signal: np.ndarray
    ) -> float:
        """
        Calculate Signal-to-Noise Ratio between original and demodulated signals
        
        Args:
            original_signal: Original message signal
            demodulated_signal: Demodulated signal
        
        Returns:
            SNR in dB
        """
        # Ensure signals have same length
        min_len = min(len(original_signal), len(demodulated_signal))
        original = original_signal[:min_len]
        demod = demodulated_signal[:min_len]
        
        # Calculate signal power
        signal_power = np.mean(original ** 2)
        
        # Calculate noise (error) power
        noise = original - demod
        noise_power = np.mean(noise ** 2)
        
        # Avoid division by zero
        if noise_power == 0:
            return float('inf')
        
        # SNR in dB
        snr_db = 10 * np.log10(signal_power / noise_power)
        
        return snr_db
    
    def calculate_distortion(
        self,
        original_signal: np.ndarray,
        demodulated_signal: np.ndarray
    ) -> float:
        """
        Calculate Total Harmonic Distortion (THD)
        
        Args:
            original_signal: Original signal
            demodulated_signal: Demodulated signal
        
        Returns:
            THD percentage
        """
        # Ensure same length
        min_len = min(len(original_signal), len(demodulated_signal))
        demod = demodulated_signal[:min_len]
        
        # Compute FFT
        fft_vals = np.fft.fft(demod)
        fft_freqs = np.fft.fftfreq(len(demod), 1/self.sample_rate)
        
        # Get magnitude spectrum (positive frequencies only)
        positive_freqs = fft_freqs[:len(fft_freqs)//2]
        magnitude = np.abs(fft_vals[:len(fft_vals)//2])
        
        # Find fundamental frequency (largest peak)
        fundamental_idx = np.argmax(magnitude)
        fundamental_power = magnitude[fundamental_idx] ** 2
        
        # Calculate harmonic powers
        harmonics_power = 0
        for i in range(2, 6):  # Up to 5th harmonic
            harmonic_idx = fundamental_idx * i
            if harmonic_idx < len(magnitude):
                harmonics_power += magnitude[harmonic_idx] ** 2
        
        # THD calculation
        if fundamental_power == 0:
            return 0.0
        
        thd = np.sqrt(harmonics_power / fundamental_power) * 100
        
        return thd