import numpy as np
from typing import Optional, Tuple
from scipy import signal


class RFChannel:
    """
    Simulates RF channel effects including noise, fading, and interference
    """
    
    def __init__(self, sample_rate: int = 44100):
        """
        Initialize RF channel simulator
        
        Args:
            sample_rate: Sampling rate in Hz
        """
        self.sample_rate = sample_rate
    
    def add_awgn_noise(
        self,
        signal_input: np.ndarray,
        snr_db: float
    ) -> Tuple[np.ndarray, float]:
        """
        Add Additive White Gaussian Noise (AWGN) to signal
        
        Args:
            signal_input: Input signal
            snr_db: Desired Signal-to-Noise Ratio in dB
        
        Returns:
            Tuple of (noisy_signal, actual_snr_db)
        """
        # Calculate signal power
        signal_power = np.mean(signal_input ** 2)
        
        # Calculate noise power from desired SNR
        snr_linear = 10 ** (snr_db / 10)
        noise_power = signal_power / snr_linear
        
        # Generate white Gaussian noise
        noise = np.random.normal(0, np.sqrt(noise_power), len(signal_input))
        
        # Add noise to signal
        noisy_signal = signal_input + noise
        
        # Calculate actual SNR
        actual_noise_power = np.mean(noise ** 2)
        actual_snr_db = 10 * np.log10(signal_power / actual_noise_power)
        
        return noisy_signal, actual_snr_db
    
    def add_colored_noise(
        self,
        signal_input: np.ndarray,
        snr_db: float,
        noise_color: str = 'pink'
    ) -> np.ndarray:
        """
        Add colored noise to signal
        
        Args:
            signal_input: Input signal
            snr_db: Signal-to-Noise Ratio in dB
            noise_color: 'pink', 'brown', 'blue', or 'violet'
        
        Returns:
            Noisy signal
        """
        # Generate white noise
        white_noise = np.random.randn(len(signal_input))
        
        # Apply coloring filter
        if noise_color == 'pink':
            # 1/f noise (pink noise)
            colored_noise = self._generate_pink_noise(white_noise)
        elif noise_color == 'brown':
            # 1/f^2 noise (brown/red noise)
            colored_noise = self._generate_brown_noise(white_noise)
        elif noise_color == 'blue':
            # f noise (blue noise)
            colored_noise = self._generate_blue_noise(white_noise)
        elif noise_color == 'violet':
            # f^2 noise (violet noise)
            colored_noise = self._generate_violet_noise(white_noise)
        else:
            colored_noise = white_noise
        
        # Scale noise to achieve desired SNR
        signal_power = np.mean(signal_input ** 2)
        noise_power = np.mean(colored_noise ** 2)
        
        snr_linear = 10 ** (snr_db / 10)
        noise_scale = np.sqrt(signal_power / (snr_linear * noise_power))
        
        scaled_noise = colored_noise * noise_scale
        noisy_signal = signal_input + scaled_noise
        
        return noisy_signal
    
    def add_multipath_fading(
        self,
        signal_input: np.ndarray,
        num_paths: int = 3,
        max_delay_ms: float = 5.0
    ) -> np.ndarray:
        """
        Simulate multipath fading
        
        Args:
            signal_input: Input signal
            num_paths: Number of propagation paths
            max_delay_ms: Maximum delay in milliseconds
        
        Returns:
            Signal with multipath fading
        """
        max_delay_samples = int(max_delay_ms * self.sample_rate / 1000)
        
        # Initialize output signal
        output = np.zeros(len(signal_input) + max_delay_samples)
        
        # Generate random path delays and attenuations
        for i in range(num_paths):
            # Random delay
            delay_samples = np.random.randint(0, max_delay_samples + 1)
            
            # Random attenuation (decreases with delay)
            attenuation = np.random.uniform(0.3, 1.0) / (i + 1)
            
            # Random phase shift
            phase_shift = np.random.uniform(0, 2 * np.pi)
            
            # Add delayed and attenuated copy
            delayed_signal = attenuation * signal_input * np.exp(1j * phase_shift)
            output[delay_samples:delay_samples + len(signal_input)] += np.real(delayed_signal)
        
        # Truncate to original length
        return output[:len(signal_input)]
    
    def add_rayleigh_fading(
        self,
        signal_input: np.ndarray,
        doppler_freq: float = 10.0
    ) -> np.ndarray:
        """
        Simulate Rayleigh fading channel
        
        Args:
            signal_input: Input signal
            doppler_freq: Maximum Doppler frequency in Hz
        
        Returns:
            Faded signal
        """
        # Generate complex Gaussian random process
        i_component = np.random.randn(len(signal_input))
        q_component = np.random.randn(len(signal_input))
        
        # Apply Doppler effect (low-pass filter)
        if doppler_freq > 0:
            cutoff = min(doppler_freq, self.sample_rate / 4)
            sos = signal.butter(4, cutoff, btype='low', fs=self.sample_rate, output='sos')
            i_component = signal.sosfilt(sos, i_component)
            q_component = signal.sosfilt(sos, q_component)
        
        # Rayleigh fading envelope
        fading_envelope = np.sqrt(i_component**2 + q_component**2)
        
        # Normalize to have mean power of 1
        fading_envelope = fading_envelope / np.sqrt(np.mean(fading_envelope**2))
        
        # Apply fading to signal
        faded_signal = signal_input * fading_envelope
        
        return faded_signal
    
    def add_rician_fading(
        self,
        signal_input: np.ndarray,
        k_factor_db: float = 10.0,
        doppler_freq: float = 10.0
    ) -> np.ndarray:
        """
        Simulate Rician fading channel (line-of-sight + multipath)
        
        Args:
            signal_input: Input signal
            k_factor_db: Rician K-factor in dB (LOS to multipath power ratio)
            doppler_freq: Maximum Doppler frequency in Hz
        
        Returns:
            Faded signal
        """
        k_linear = 10 ** (k_factor_db / 10)
        
        # LOS component
        los_amplitude = np.sqrt(k_linear / (k_linear + 1))
        
        # Scattered component (Rayleigh)
        scattered_amplitude = np.sqrt(1 / (k_linear + 1))
        
        # Generate Rayleigh component
        rayleigh_component = self.add_rayleigh_fading(
            signal_input * scattered_amplitude,
            doppler_freq
        )
        
        # Add LOS component
        rician_signal = los_amplitude * signal_input + rayleigh_component
        
        return rician_signal
    
    def add_interference(
        self,
        signal_input: np.ndarray,
        interference_freq: float,
        interference_power_db: float = -10.0
    ) -> np.ndarray:
        """
        Add sinusoidal interference (co-channel or adjacent channel)
        
        Args:
            signal_input: Input signal
            interference_freq: Interference frequency in Hz
            interference_power_db: Interference power relative to signal (dB)
        
        Returns:
            Signal with interference
        """
        # Generate interference signal
        duration = len(signal_input) / self.sample_rate
        t = np.linspace(0, duration, len(signal_input), endpoint=False)
        
        interference = np.sin(2 * np.pi * interference_freq * t)
        
        # Calculate signal power
        signal_power = np.mean(signal_input ** 2)
        
        # Scale interference to desired power level
        power_ratio = 10 ** (interference_power_db / 10)
        interference_amplitude = np.sqrt(signal_power * power_ratio)
        
        interference = interference * interference_amplitude
        
        # Add interference to signal
        interfered_signal = signal_input + interference
        
        return interfered_signal
    
    def add_frequency_offset(
        self,
        signal_input: np.ndarray,
        offset_hz: float
    ) -> np.ndarray:
        """
        Add carrier frequency offset
        
        Args:
            signal_input: Input signal
            offset_hz: Frequency offset in Hz
        
        Returns:
            Signal with frequency offset
        """
        duration = len(signal_input) / self.sample_rate
        t = np.linspace(0, duration, len(signal_input), endpoint=False)
        
        # Complex exponential for frequency shift
        freq_shift = np.exp(1j * 2 * np.pi * offset_hz * t)
        
        # Apply frequency offset
        shifted_signal = signal_input * np.real(freq_shift)
        
        return shifted_signal
    
    def add_phase_noise(
        self,
        signal_input: np.ndarray,
        phase_noise_std: float = 0.1
    ) -> np.ndarray:
        """
        Add phase noise (simulates oscillator imperfections)
        
        Args:
            signal_input: Input signal
            phase_noise_std: Standard deviation of phase noise in radians
        
        Returns:
            Signal with phase noise
        """
        # Generate random phase noise
        phase_noise = np.random.normal(0, phase_noise_std, len(signal_input))
        
        # Cumulative phase (random walk)
        cumulative_phase = np.cumsum(phase_noise)
        
        # Apply phase noise
        noisy_signal = signal_input * np.cos(cumulative_phase)
        
        return noisy_signal
    
    def add_attenuation(
        self,
        signal_input: np.ndarray,
        attenuation_db: float
    ) -> np.ndarray:
        """
        Apply signal attenuation (path loss)
        
        Args:
            signal_input: Input signal
            attenuation_db: Attenuation in dB
        
        Returns:
            Attenuated signal
        """
        attenuation_linear = 10 ** (-attenuation_db / 20)
        return signal_input * attenuation_linear
    
    def _generate_pink_noise(self, white_noise: np.ndarray) -> np.ndarray:
        """Generate pink noise (1/f) from white noise"""
        # Simple approximation using filtering
        b = [0.049922035, -0.095993537, 0.050612699, -0.004408786]
        a = [1, -2.494956002, 2.017265875, -0.522189400]
        return signal.lfilter(b, a, white_noise)
    
    def _generate_brown_noise(self, white_noise: np.ndarray) -> np.ndarray:
        """Generate brown noise (1/f^2) from white noise"""
        # Cumulative sum (integration)
        return np.cumsum(white_noise)
    
    def _generate_blue_noise(self, white_noise: np.ndarray) -> np.ndarray:
        """Generate blue noise (f) from white noise"""
        # Differentiation
        return np.diff(white_noise, prepend=white_noise[0])
    
    def _generate_violet_noise(self, white_noise: np.ndarray) -> np.ndarray:
        """Generate violet noise (f^2) from white noise"""
        # Second differentiation
        return np.diff(np.diff(white_noise, prepend=white_noise[0]), prepend=white_noise[0])
    
    def simulate_rssi_based_noise(
        self,
        signal_input: np.ndarray,
        rssi_dbm: float
    ) -> Tuple[np.ndarray, float]:
        """
        Add noise based on RSSI measurement
        Converts RSSI to SNR and adds appropriate noise
        
        Args:
            signal_input: Input signal
            rssi_dbm: Received Signal Strength Indicator in dBm
        
        Returns:
            Tuple of (noisy_signal, estimated_snr_db)
        """
        # Estimate SNR from RSSI
        # Typical relationship: SNR improves by ~1dB per 1dBm increase in RSSI
        # Assume noise floor around -90 dBm
        noise_floor_dbm = -90
        snr_db = rssi_dbm - noise_floor_dbm
        
        # Clip SNR to reasonable range
        snr_db = np.clip(snr_db, 0, 50)
        
        # Add AWGN based on calculated SNR
        noisy_signal, actual_snr = self.add_awgn_noise(signal_input, snr_db)
        
        return noisy_signal, actual_snr
    
    def calculate_ber(
        self,
        original_bits: np.ndarray,
        received_bits: np.ndarray
    ) -> float:
        """
        Calculate Bit Error Rate
        
        Args:
            original_bits: Original transmitted bits
            received_bits: Received bits
        
        Returns:
            BER (Bit Error Rate)
        """
        # Ensure same length
        min_len = min(len(original_bits), len(received_bits))
        original = original_bits[:min_len]
        received = received_bits[:min_len]
        
        # Count bit errors
        errors = np.sum(original != received)
        
        # Calculate BER
        ber = errors / min_len
        
        return ber
    
    def estimate_channel_quality(
        self,
        signal_input: np.ndarray,
        noisy_signal: np.ndarray
    ) -> dict:
        """
        Estimate channel quality metrics
        
        Args:
            signal_input: Original signal
            noisy_signal: Signal after channel
        
        Returns:
            Dictionary with quality metrics
        """
        # Calculate SNR
        signal_power = np.mean(signal_input ** 2)
        noise = noisy_signal - signal_input
        noise_power = np.mean(noise ** 2)
        
        snr_db = 10 * np.log10(signal_power / noise_power) if noise_power > 0 else float('inf')
        
        # Calculate correlation
        correlation = np.corrcoef(signal_input, noisy_signal)[0, 1]
        
        # Calculate MSE
        mse = np.mean((signal_input - noisy_signal) ** 2)
        
        return {
            'snr_db': snr_db,
            'correlation': correlation,
            'mse': mse,
            'signal_power': signal_power,
            'noise_power': noise_power
        }