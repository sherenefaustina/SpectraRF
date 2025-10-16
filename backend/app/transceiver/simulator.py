import numpy as np
import asyncio
from typing import Dict, Optional, Tuple
import json
from datetime import datetime

from .modulator import Modulator, create_test_signal
from .demodulator import Demodulator
from .channel import RFChannel


class TransceiverSimulator:
    """
    Complete RF Transceiver Simulation System
    Handles modulation, channel effects, and demodulation
    """
    
    def __init__(self, sample_rate: int = 44100):
        """
        Initialize transceiver simulator
        
        Args:
            sample_rate: Sampling rate in Hz
        """
        self.sample_rate = sample_rate
        self.modulator = Modulator(sample_rate)
        self.demodulator = Demodulator(sample_rate)
        self.channel = RFChannel(sample_rate)
        
        self.simulation_results = {}
    
    def run_simulation(
        self,
        message_signal: np.ndarray,
        config: Dict
    ) -> Dict:
        """
        Run complete transceiver simulation
        
        Args:
            message_signal: Input message signal
            config: Simulation configuration dict with keys:
                - modulation_type: 'AM' or 'FM'
                - carrier_freq: Carrier frequency in Hz
                - snr_db: Signal-to-Noise Ratio in dB
                - add_interference: Boolean
                - add_fading: Boolean
                - etc.
        
        Returns:
            Dictionary with simulation results
        """
        print(f"🚀 Starting transceiver simulation...")
        print(f"   Modulation: {config.get('modulation_type', 'AM')}")
        print(f"   Carrier: {config.get('carrier_freq', 10000)} Hz")
        print(f"   SNR: {config.get('snr_db', 20)} dB")
        
        # Step 1: Modulation
        modulated_signal, time_array = self._modulate_signal(message_signal, config)
        
        # Step 2: Channel Effects
        channel_signal, actual_snr = self._apply_channel_effects(modulated_signal, config)
        
        # Step 3: Demodulation
        demodulated_signal = self._demodulate_signal(channel_signal, config)
        
        # Step 4: Calculate Metrics
        metrics = self._calculate_metrics(message_signal, demodulated_signal, actual_snr)
        
        # Store results
        results = {
            'original_signal': message_signal.tolist()[:1000],  # Limit size
            'modulated_signal': modulated_signal.tolist()[:1000],
            'channel_signal': channel_signal.tolist()[:1000],
            'demodulated_signal': demodulated_signal.tolist()[:1000],
            'time_array': time_array.tolist()[:1000],
            'metrics': metrics,
            'config': config,
            'timestamp': datetime.utcnow().isoformat()
        }
        
        self.simulation_results = results
        
        print(f"✅ Simulation complete!")
        print(f"   SNR: {metrics['snr_db']:.2f} dB")
        print(f"   BER: {metrics['ber']:.6f}")
        
        return results
    
    def _modulate_signal(
        self,
        message_signal: np.ndarray,
        config: Dict
    ) -> Tuple[np.ndarray, np.ndarray]:
        """Modulate the message signal"""
        modulation_type = config.get('modulation_type', 'AM').upper()
        carrier_freq = config.get('carrier_freq', 10000)
        
        if modulation_type == 'AM':
            modulation_index = config.get('modulation_index', 0.5)
            modulated, time_array = self.modulator.amplitude_modulation(
                message_signal,
                carrier_freq,
                modulation_index
            )
        
        elif modulation_type == 'FM':
            frequency_deviation = config.get('frequency_deviation', 5000)
            modulated, time_array = self.modulator.frequency_modulation(
                message_signal,
                carrier_freq,
                frequency_deviation
            )
        
        elif modulation_type == 'PM':
            phase_deviation = config.get('phase_deviation', np.pi/2)
            modulated, time_array = self.modulator.phase_modulation(
                message_signal,
                carrier_freq,
                phase_deviation
            )
        
        else:
            # Default to AM
            modulated, time_array = self.modulator.amplitude_modulation(
                message_signal,
                carrier_freq,
                0.5
            )
        
        return modulated, time_array
    
    def _apply_channel_effects(
        self,
        signal: np.ndarray,
        config: Dict
    ) -> Tuple[np.ndarray, float]:
        """Apply channel effects (noise, fading, interference)"""
        channel_signal = signal.copy()
        snr_db = config.get('snr_db', 20)
        
        # Add AWGN noise
        channel_signal, actual_snr = self.channel.add_awgn_noise(channel_signal, snr_db)
        
        # Optional: Add fading
        if config.get('add_fading', False):
            fading_type = config.get('fading_type', 'rayleigh')
            if fading_type.lower() == 'rayleigh':
                doppler = config.get('doppler_freq', 10)
                channel_signal = self.channel.add_rayleigh_fading(channel_signal, doppler)
            elif fading_type.lower() == 'rician':
                k_factor = config.get('k_factor_db', 10)
                doppler = config.get('doppler_freq', 10)
                channel_signal = self.channel.add_rician_fading(channel_signal, k_factor, doppler)
        
        # Optional: Add interference
        if config.get('add_interference', False):
            interference_freq = config.get('interference_freq', 12000)
            interference_power = config.get('interference_power_db', -10)
            channel_signal = self.channel.add_interference(
                channel_signal,
                interference_freq,
                interference_power
            )
        
        # Optional: Add multipath
        if config.get('add_multipath', False):
            num_paths = config.get('num_paths', 3)
            max_delay = config.get('max_delay_ms', 5)
            channel_signal = self.channel.add_multipath_fading(
                channel_signal,
                num_paths,
                max_delay
            )
        
        return channel_signal, actual_snr
    
    def _demodulate_signal(
        self,
        signal: np.ndarray,
        config: Dict
    ) -> np.ndarray:
        """Demodulate the received signal"""
        modulation_type = config.get('modulation_type', 'AM').upper()
        carrier_freq = config.get('carrier_freq', 10000)
        
        if modulation_type == 'AM':
            demodulated = self.demodulator.amplitude_demodulation(signal, carrier_freq)
        
        elif modulation_type == 'FM':
            demodulated = self.demodulator.frequency_demodulation(signal, carrier_freq)
        
        elif modulation_type == 'PM':
            demodulated = self.demodulator.phase_demodulation(signal, carrier_freq)
        
        else:
            demodulated = self.demodulator.amplitude_demodulation(signal, carrier_freq)
        
        return demodulated
    
    def _calculate_metrics(
        self,
        original: np.ndarray,
        demodulated: np.ndarray,
        snr_db: float
    ) -> Dict:
        """Calculate performance metrics"""
        
        # Align signals (they might have different lengths)
        min_len = min(len(original), len(demodulated))
        original_aligned = original[:min_len]
        demodulated_aligned = demodulated[:min_len]
        
        # Calculate SNR
        calculated_snr = self.demodulator.calculate_snr(original_aligned, demodulated_aligned)
        
        # Calculate correlation
        correlation = np.corrcoef(original_aligned, demodulated_aligned)[0, 1]
        
        # Calculate MSE
        mse = np.mean((original_aligned - demodulated_aligned) ** 2)
        
        # Calculate RMSE
        rmse = np.sqrt(mse)
        
        # Simulate BER (for digital signals, we approximate from SNR)
        ber = self._estimate_ber_from_snr(calculated_snr)
        
        # Calculate THD
        try:
            thd = self.demodulator.calculate_distortion(original_aligned, demodulated_aligned)
        except:
            thd = 0.0
        
        return {
            'snr_db': calculated_snr,
            'input_snr_db': snr_db,
            'correlation': correlation,
            'mse': mse,
            'rmse': rmse,
            'ber': ber,
            'thd_percent': thd
        }
    
    def _estimate_ber_from_snr(self, snr_db: float) -> float:
        """
        Estimate Bit Error Rate from SNR
        Uses theoretical BER curves for BPSK/QPSK
        """
        import scipy.special as sp
        
        snr_linear = 10 ** (snr_db / 10)
        
        # BPSK theoretical BER: 0.5 * erfc(sqrt(SNR))
        ber = 0.5 * sp.erfc(np.sqrt(snr_linear))
        
        return max(ber, 1e-10)  # Minimum BER
    
    def get_spectrum(
        self,
        signal: np.ndarray,
        nfft: int = 2048
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Calculate frequency spectrum of signal
        
        Args:
            signal: Input signal
            nfft: FFT size
        
        Returns:
            Tuple of (frequencies, magnitudes)
        """
        # Compute FFT
        fft_vals = np.fft.fft(signal, nfft)
        fft_freqs = np.fft.fftfreq(nfft, 1/self.sample_rate)
        
        # Get positive frequencies only
        positive_idx = fft_freqs >= 0
        frequencies = fft_freqs[positive_idx]
        magnitudes = np.abs(fft_vals[positive_idx])
        
        # Convert to dB
        magnitudes_db = 20 * np.log10(magnitudes + 1e-10)
        
        return frequencies, magnitudes_db


async def run_simulation_task(websocket, params: Dict):
    """
    Asynchronous task to run simulation and stream results via WebSocket
    
    Args:
        websocket: WebSocket connection
        params: Simulation parameters
    """
    try:
        # Initialize simulator
        sample_rate = params.get('sample_rate', 44100)
        simulator = TransceiverSimulator(sample_rate)
        
        # Send progress update
        await websocket.send_json({
            'type': 'progress',
            'stage': 'initialization',
            'message': 'Simulator initialized'
        })
        
        # Generate or load message signal
        signal_source = params.get('signal_source', 'synthetic')
        
        if signal_source == 'synthetic':
            # Generate test signal
            freq = params.get('message_freq', 1000)
            duration = params.get('duration', 1.0)
            message_signal = create_test_signal(freq, duration, sample_rate)
        
        elif signal_source == 'audio':
            # Load audio file (to be implemented)
            from ..signal_processing.audio_handler import load_audio
            audio_path = params.get('audio_path')
            message_signal = load_audio(audio_path, sample_rate)
        
        else:
            # Use real RSSI-based noise
            message_signal = create_test_signal(1000, 1.0, sample_rate)
        
        await websocket.send_json({
            'type': 'progress',
            'stage': 'signal_loaded',
            'message': 'Message signal ready'
        })
        
        # Run simulation
        results = simulator.run_simulation(message_signal, params)
        
        # Send results
        await websocket.send_json({
            'type': 'simulation_complete',
            'results': results
        })
    
    except Exception as e:
        await websocket.send_json({
            'type': 'error',
            'message': str(e)
        })
        print(f"❌ Simulation error: {e}")