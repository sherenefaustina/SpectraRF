import numpy as np
from typing import Tuple, Optional
import warnings
warnings.filterwarnings('ignore')


class Modulator:
    """
    RF Signal Modulator supporting AM and FM modulation
    """
    
    def __init__(self, sample_rate: int = 44100):
        """
        Initialize modulator
        
        Args:
            sample_rate: Sampling rate in Hz (default 44100 for audio)
        """
        self.sample_rate = sample_rate
    
    def amplitude_modulation(
        self,
        message_signal: np.ndarray,
        carrier_freq: float,
        modulation_index: float = 0.5
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Perform Amplitude Modulation (AM)
        
        Args:
            message_signal: Input message signal (baseband)
            carrier_freq: Carrier frequency in Hz
            modulation_index: Modulation depth (0 to 1, default 0.5)
        
        Returns:
            Tuple of (modulated_signal, time_array)
        """
        # Normalize message signal to [-1, 1]
        message_signal = self._normalize_signal(message_signal)
        
        # Create time array
        duration = len(message_signal) / self.sample_rate
        t = np.linspace(0, duration, len(message_signal), endpoint=False)
        
        # Generate carrier signal
        carrier = np.cos(2 * np.pi * carrier_freq * t)
        
        # AM modulation: s(t) = Ac[1 + μ*m(t)]*cos(2πfc*t)
        # where μ is modulation index, m(t) is message signal
        modulated_signal = (1 + modulation_index * message_signal) * carrier
        
        return modulated_signal, t
    
    def frequency_modulation(
        self,
        message_signal: np.ndarray,
        carrier_freq: float,
        frequency_deviation: float = 5000.0
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Perform Frequency Modulation (FM)
        
        Args:
            message_signal: Input message signal (baseband)
            carrier_freq: Carrier frequency in Hz
            frequency_deviation: Maximum frequency deviation in Hz (default 5000)
        
        Returns:
            Tuple of (modulated_signal, time_array)
        """
        # Normalize message signal to [-1, 1]
        message_signal = self._normalize_signal(message_signal)
        
        # Create time array
        duration = len(message_signal) / self.sample_rate
        t = np.linspace(0, duration, len(message_signal), endpoint=False)
        
        # Calculate instantaneous frequency
        # f(t) = fc + kf*m(t), where kf is frequency deviation
        instantaneous_freq = carrier_freq + frequency_deviation * message_signal
        
        # Calculate phase by integrating frequency
        # φ(t) = 2π * ∫f(t)dt
        phase = 2 * np.pi * np.cumsum(instantaneous_freq) / self.sample_rate
        
        # FM modulation: s(t) = Ac*cos(φ(t))
        modulated_signal = np.cos(phase)
        
        return modulated_signal, t
    
    def single_sideband_modulation(
        self,
        message_signal: np.ndarray,
        carrier_freq: float,
        sideband: str = 'upper'
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Perform Single Sideband (SSB) Modulation
        
        Args:
            message_signal: Input message signal
            carrier_freq: Carrier frequency in Hz
            sideband: 'upper' or 'lower' sideband
        
        Returns:
            Tuple of (modulated_signal, time_array)
        """
        # Normalize message signal
        message_signal = self._normalize_signal(message_signal)
        
        # Create time array
        duration = len(message_signal) / self.sample_rate
        t = np.linspace(0, duration, len(message_signal), endpoint=False)
        
        # Generate carrier
        carrier = np.cos(2 * np.pi * carrier_freq * t)
        
        # Generate Hilbert transform (90-degree phase shift) of message
        from scipy.signal import hilbert
        analytic_signal = hilbert(message_signal)
        message_hilbert = np.imag(analytic_signal)
        
        # Generate quadrature carrier (90-degree phase shift)
        carrier_quad = np.sin(2 * np.pi * carrier_freq * t)
        
        # SSB modulation
        if sideband.lower() == 'upper':
            # USB: s(t) = m(t)*cos(2πfc*t) - m_hat(t)*sin(2πfc*t)
            modulated_signal = message_signal * carrier - message_hilbert * carrier_quad
        else:
            # LSB: s(t) = m(t)*cos(2πfc*t) + m_hat(t)*sin(2πfc*t)
            modulated_signal = message_signal * carrier + message_hilbert * carrier_quad
        
        return modulated_signal, t
    
    def phase_modulation(
        self,
        message_signal: np.ndarray,
        carrier_freq: float,
        phase_deviation: float = np.pi/2
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Perform Phase Modulation (PM)
        
        Args:
            message_signal: Input message signal
            carrier_freq: Carrier frequency in Hz
            phase_deviation: Maximum phase deviation in radians
        
        Returns:
            Tuple of (modulated_signal, time_array)
        """
        # Normalize message signal
        message_signal = self._normalize_signal(message_signal)
        
        # Create time array
        duration = len(message_signal) / self.sample_rate
        t = np.linspace(0, duration, len(message_signal), endpoint=False)
        
        # PM modulation: s(t) = Ac*cos(2πfc*t + kp*m(t))
        # where kp is phase deviation
        phase = 2 * np.pi * carrier_freq * t + phase_deviation * message_signal
        modulated_signal = np.cos(phase)
        
        return modulated_signal, t
    
    def quadrature_amplitude_modulation(
        self,
        message_i: np.ndarray,
        message_q: np.ndarray,
        carrier_freq: float
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Perform Quadrature Amplitude Modulation (QAM)
        
        Args:
            message_i: In-phase message signal
            message_q: Quadrature message signal
            carrier_freq: Carrier frequency in Hz
        
        Returns:
            Tuple of (modulated_signal, time_array)
        """
        # Ensure both signals have same length
        min_len = min(len(message_i), len(message_q))
        message_i = message_i[:min_len]
        message_q = message_q[:min_len]
        
        # Normalize signals
        message_i = self._normalize_signal(message_i)
        message_q = self._normalize_signal(message_q)
        
        # Create time array
        duration = len(message_i) / self.sample_rate
        t = np.linspace(0, duration, len(message_i), endpoint=False)
        
        # Generate in-phase and quadrature carriers
        carrier_i = np.cos(2 * np.pi * carrier_freq * t)
        carrier_q = np.sin(2 * np.pi * carrier_freq * t)
        
        # QAM: s(t) = I(t)*cos(2πfc*t) - Q(t)*sin(2πfc*t)
        modulated_signal = message_i * carrier_i - message_q * carrier_q
        
        return modulated_signal, t
    
    def _normalize_signal(self, signal: np.ndarray) -> np.ndarray:
        """
        Normalize signal to [-1, 1] range
        
        Args:
            signal: Input signal
        
        Returns:
            Normalized signal
        """
        if np.max(np.abs(signal)) == 0:
            return signal
        
        return signal / np.max(np.abs(signal))
    
    def generate_carrier(
        self,
        carrier_freq: float,
        duration: float,
        amplitude: float = 1.0
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Generate pure carrier signal
        
        Args:
            carrier_freq: Carrier frequency in Hz
            duration: Signal duration in seconds
            amplitude: Carrier amplitude
        
        Returns:
            Tuple of (carrier_signal, time_array)
        """
        num_samples = int(duration * self.sample_rate)
        t = np.linspace(0, duration, num_samples, endpoint=False)
        carrier = amplitude * np.cos(2 * np.pi * carrier_freq * t)
        
        return carrier, t
    
    def calculate_bandwidth(
        self,
        message_bandwidth: float,
        modulation_type: str,
        **kwargs
    ) -> float:
        """
        Calculate transmission bandwidth for different modulation schemes
        
        Args:
            message_bandwidth: Bandwidth of message signal in Hz
            modulation_type: 'AM', 'FM', 'SSB', 'PM', 'QAM'
            **kwargs: Additional parameters (e.g., frequency_deviation for FM)
        
        Returns:
            Transmission bandwidth in Hz
        """
        if modulation_type.upper() == 'AM':
            # AM bandwidth = 2 * message bandwidth
            return 2 * message_bandwidth
        
        elif modulation_type.upper() == 'FM':
            # Carson's rule: BW ≈ 2(Δf + fm)
            freq_deviation = kwargs.get('frequency_deviation', 5000)
            return 2 * (freq_deviation + message_bandwidth)
        
        elif modulation_type.upper() == 'SSB':
            # SSB bandwidth = message bandwidth
            return message_bandwidth
        
        elif modulation_type.upper() == 'PM':
            # Similar to FM
            phase_deviation = kwargs.get('phase_deviation', np.pi/2)
            # Approximate bandwidth
            return 2 * (phase_deviation + 1) * message_bandwidth
        
        elif modulation_type.upper() == 'QAM':
            # QAM bandwidth ≈ 2 * symbol rate
            return 2 * message_bandwidth
        
        else:
            return 2 * message_bandwidth


def create_test_signal(frequency: float = 1000.0, duration: float = 1.0, sample_rate: int = 44100) -> np.ndarray:
    """
    Create a test sinusoidal signal
    
    Args:
        frequency: Signal frequency in Hz
        duration: Signal duration in seconds
        sample_rate: Sampling rate in Hz
    
    Returns:
        Test signal array
    """
    num_samples = int(duration * sample_rate)
    t = np.linspace(0, duration, num_samples, endpoint=False)
    signal = np.sin(2 * np.pi * frequency * t)
    
    return signal


def create_multitone_signal(
    frequencies: list,
    duration: float = 1.0,
    sample_rate: int = 44100
) -> np.ndarray:
    """
    Create a multi-tone test signal
    
    Args:
        frequencies: List of frequencies in Hz
        duration: Signal duration in seconds
        sample_rate: Sampling rate in Hz
    
    Returns:
        Multi-tone signal array
    """
    num_samples = int(duration * sample_rate)
    t = np.linspace(0, duration, num_samples, endpoint=False)
    
    signal = np.zeros(num_samples)
    for freq in frequencies:
        signal += np.sin(2 * np.pi * freq * t)
    
    # Normalize
    signal = signal / len(frequencies)
    
    return signal