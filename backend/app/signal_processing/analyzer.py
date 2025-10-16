import numpy as np
from typing import Dict, Tuple, List
from scipy import signal, stats


class SignalAnalyzer:
    """
    Comprehensive signal analysis and metrics calculation
    """
    
    def __init__(self, sample_rate: int = 44100):
        """
        Initialize signal analyzer
        
        Args:
            sample_rate: Sampling rate in Hz
        """
        self.sample_rate = sample_rate
    
    def calculate_snr(
        self,
        clean_signal: np.ndarray,
        noisy_signal: np.ndarray
    ) -> float:
        """
        Calculate Signal-to-Noise Ratio
        
        Args:
            clean_signal: Original signal without noise
            noisy_signal: Signal with noise
        
        Returns:
            SNR in dB
        """
        # Align signals
        min_len = min(len(clean_signal), len(noisy_signal))
        clean = clean_signal[:min_len]
        noisy = noisy_signal[:min_len]
        
        # Calculate signal power
        signal_power = np.mean(clean ** 2)
        
        # Calculate noise power
        noise = noisy - clean
        noise_power = np.mean(noise ** 2)
        
        # Avoid division by zero
        if noise_power == 0:
            return float('inf')
        
        # SNR in dB
        snr_db = 10 * np.log10(signal_power / noise_power)
        
        return snr_db
    
    def calculate_ber(
        self,
        transmitted_bits: np.ndarray,
        received_bits: np.ndarray
    ) -> Dict:
        """
        Calculate Bit Error Rate and related metrics
        
        Args:
            transmitted_bits: Original bits
            received_bits: Received bits
        
        Returns:
            Dictionary with BER metrics
        """
        min_len = min(len(transmitted_bits), len(received_bits))
        tx = transmitted_bits[:min_len]
        rx = received_bits[:min_len]
        
        # Count errors
        errors = np.sum(tx != rx)
        
        # BER
        ber = errors / min_len if min_len > 0 else 0
        
        # Error locations
        error_indices = np.where(tx != rx)[0]
        
        # Burst error detection
        if len(error_indices) > 1:
            error_gaps = np.diff(error_indices)
            burst_threshold = 10
            burst_errors = np.sum(error_gaps < burst_threshold)
        else:
            burst_errors = 0
        
        return {
            'ber': float(ber),
            'total_bits': int(min_len),
            'error_bits': int(errors),
            'error_rate_percent': float(ber * 100),
            'burst_errors': int(burst_errors)
        }
    
    def calculate_evm(
        self,
        reference_signal: np.ndarray,
        received_signal: np.ndarray
    ) -> float:
        """
        Calculate Error Vector Magnitude (EVM)
        
        Args:
            reference_signal: Ideal reference signal
            received_signal: Actual received signal
        
        Returns:
            EVM in percentage
        """
        min_len = min(len(reference_signal), len(received_signal))
        ref = reference_signal[:min_len]
        rcv = received_signal[:min_len]
        
        # Error vector
        error = rcv - ref
        
        # RMS error power
        error_power = np.mean(np.abs(error) ** 2)
        
        # RMS reference power
        ref_power = np.mean(np.abs(ref) ** 2)
        
        if ref_power == 0:
            return 0.0
        
        # EVM in percentage
        evm = np.sqrt(error_power / ref_power) * 100
        
        return float(evm)
    
    def calculate_thd(self, signal_input: np.ndarray, fundamental_freq: float = None) -> float:
        """
        Calculate Total Harmonic Distortion (THD)
        
        Args:
            signal_input: Input signal
            fundamental_freq: Fundamental frequency (auto-detected if None)
        
        Returns:
            THD in percentage
        """
        # Compute FFT
        fft_vals = np.fft.fft(signal_input)
        fft_freqs = np.fft.fftfreq(len(signal_input), 1/self.sample_rate)
        
        # Positive frequencies only
        positive_idx = fft_freqs > 0
        freqs = fft_freqs[positive_idx]
        magnitudes = np.abs(fft_vals[positive_idx])
        
        # Find fundamental frequency
        if fundamental_freq is None:
            fundamental_idx = np.argmax(magnitudes)
        else:
            fundamental_idx = np.argmin(np.abs(freqs - fundamental_freq))
        
        fundamental_power = magnitudes[fundamental_idx] ** 2
        
        # Calculate harmonic powers (2nd to 10th harmonic)
        harmonics_power = 0
        fundamental_freq_val = freqs[fundamental_idx]
        
        for n in range(2, 11):
            harmonic_freq = n * fundamental_freq_val
            harmonic_idx = np.argmin(np.abs(freqs - harmonic_freq))
            
            if harmonic_idx < len(magnitudes):
                harmonics_power += magnitudes[harmonic_idx] ** 2
        
        if fundamental_power == 0:
            return 0.0
        
        # THD calculation
        thd = np.sqrt(harmonics_power / fundamental_power) * 100
        
        return float(thd)
    
    def calculate_sinad(
        self,
        signal_input: np.ndarray,
        fundamental_freq: float = None
    ) -> float:
        """
        Calculate Signal-to-Noise-And-Distortion (SINAD)
        
        Args:
            signal_input: Input signal
            fundamental_freq: Fundamental frequency
        
        Returns:
            SINAD in dB
        """
        # Compute FFT
        fft_vals = np.fft.fft(signal_input)
        fft_freqs = np.fft.fftfreq(len(signal_input), 1/self.sample_rate)
        
        positive_idx = fft_freqs > 0
        freqs = fft_freqs[positive_idx]
        magnitudes = np.abs(fft_vals[positive_idx])
        
        # Find fundamental
        if fundamental_freq is None:
            fundamental_idx = np.argmax(magnitudes)
        else:
            fundamental_idx = np.argmin(np.abs(freqs - fundamental_freq))
        
        # Total signal power
        total_power = np.sum(magnitudes ** 2)
        
        # Fundamental power
        fundamental_power = magnitudes[fundamental_idx] ** 2
        
        # Noise + distortion power
        nad_power = total_power - fundamental_power
        
        if nad_power == 0:
            return float('inf')
        
        # SINAD in dB
        sinad = 10 * np.log10(fundamental_power / nad_power)
        
        return float(sinad)
    
    def calculate_papr(self, signal_input: np.ndarray) -> float:
        """
        Calculate Peak-to-Average Power Ratio (PAPR)
        
        Args:
            signal_input: Input signal
        
        Returns:
            PAPR in dB
        """
        # Peak power
        peak_power = np.max(np.abs(signal_input)) ** 2
        
        # Average power
        avg_power = np.mean(signal_input ** 2)
        
        if avg_power == 0:
            return 0.0
        
        # PAPR in dB
        papr = 10 * np.log10(peak_power / avg_power)
        
        return float(papr)
    
    def analyze_spectrum(self, signal_input: np.ndarray, nfft: int = 2048) -> Dict:
        """
        Perform spectral analysis
        
        Args:
            signal_input: Input signal
            nfft: FFT size
        
        Returns:
            Dictionary with spectral metrics
        """
        # Compute FFT
        fft_vals = np.fft.fft(signal_input, nfft)
        fft_freqs = np.fft.fftfreq(nfft, 1/self.sample_rate)
        
        # Positive frequencies
        positive_idx = fft_freqs >= 0
        freqs = fft_freqs[positive_idx]
        magnitudes = np.abs(fft_vals[positive_idx])
        power = magnitudes ** 2
        
        # Convert to dB
        magnitudes_db = 20 * np.log10(magnitudes + 1e-10)
        
        # Find peak frequency
        peak_idx = np.argmax(magnitudes)
        peak_freq = freqs[peak_idx]
        peak_power_db = magnitudes_db[peak_idx]
        
        # Calculate bandwidth (3dB bandwidth)
        threshold = peak_power_db - 3
        above_threshold = magnitudes_db > threshold
        bandwidth_indices = np.where(above_threshold)[0]
        
        if len(bandwidth_indices) > 1:
            bandwidth = freqs[bandwidth_indices[-1]] - freqs[bandwidth_indices[0]]
        else:
            bandwidth = 0.0
        
        # Spectral centroid
        spectral_centroid = np.sum(freqs * power) / np.sum(power)
        
        # Spectral spread
        spectral_spread = np.sqrt(np.sum(((freqs - spectral_centroid) ** 2) * power) / np.sum(power))
        
        return {
            'frequencies': freqs.tolist(),
            'magnitudes_db': magnitudes_db.tolist(),
            'peak_frequency': float(peak_freq),
            'peak_power_db': float(peak_power_db),
            'bandwidth_3db': float(bandwidth),
            'spectral_centroid': float(spectral_centroid),
            'spectral_spread': float(spectral_spread)
        }
    
    def calculate_correlation(
        self,
        signal1: np.ndarray,
        signal2: np.ndarray
    ) -> Dict:
        """
        Calculate correlation between two signals
        
        Args:
            signal1: First signal
            signal2: Second signal
        
        Returns:
            Dictionary with correlation metrics
        """
        min_len = min(len(signal1), len(signal2))
        s1 = signal1[:min_len]
        s2 = signal2[:min_len]
        
        # Pearson correlation
        pearson_corr, pearson_pval = stats.pearsonr(s1, s2)
        
        # Cross-correlation
        cross_corr = np.correlate(s1, s2, mode='full')
        max_corr_idx = np.argmax(np.abs(cross_corr))
        max_corr_value = cross_corr[max_corr_idx]
        lag = max_corr_idx - (len(s1) - 1)
        
        # Normalized cross-correlation
        norm_cross_corr = cross_corr / (np.sqrt(np.sum(s1**2) * np.sum(s2**2)))
        max_norm_corr = norm_cross_corr[max_corr_idx]
        
        return {
            'pearson_correlation': float(pearson_corr),
            'pearson_pvalue': float(pearson_pval),
            'max_cross_correlation': float(max_corr_value),
            'max_normalized_correlation': float(max_norm_corr),
            'lag_samples': int(lag),
            'lag_seconds': float(lag / self.sample_rate)
        }
    
    def detect_signal_impairments(self, signal_input: np.ndarray) -> Dict:
        """
        Detect common signal impairments
        
        Args:
            signal_input: Input signal
        
        Returns:
            Dictionary with detected impairments
        """
        impairments = {
            'clipping': False,
            'dc_offset': False,
            'excessive_noise': False,
            'silence': False,
            'distortion': False
        }
        
        # Check for clipping
        max_val = np.max(np.abs(signal_input))
        if max_val > 0.95:
            impairments['clipping'] = True
        
        # Check for DC offset
        dc_offset = np.mean(signal_input)
        if abs(dc_offset) > 0.1:
            impairments['dc_offset'] = True
        
        # Check for silence
        rms = np.sqrt(np.mean(signal_input ** 2))
        if rms < 0.01:
            impairments['silence'] = True
        
        # Check for excessive noise (high variance)
        variance = np.var(signal_input)
        if variance > 0.5:
            impairments['excessive_noise'] = True
        
        # Check for distortion (high THD)
        thd = self.calculate_thd(signal_input)
        if thd > 10:  # More than 10% THD
            impairments['distortion'] = True
        
        return impairments
    
    def calculate_crest_factor(self, signal_input: np.ndarray) -> float:
        """
        Calculate crest factor (peak-to-RMS ratio)
        
        Args:
            signal_input: Input signal
        
        Returns:
            Crest factor in dB
        """
        peak = np.max(np.abs(signal_input))
        rms = np.sqrt(np.mean(signal_input ** 2))
        
        if rms == 0:
            return 0.0
        
        crest_factor = 20 * np.log10(peak / rms)
        
        return float(crest_factor)
    
    def comprehensive_analysis(
        self,
        original_signal: np.ndarray,
        processed_signal: np.ndarray,
        config: Dict = None
    ) -> Dict:
        """
        Perform comprehensive signal analysis
        
        Args:
            original_signal: Original/reference signal
            processed_signal: Processed/received signal
            config: Optional configuration parameters
        
        Returns:
            Complete analysis report
        """
        if config is None:
            config = {}
        
        print("📊 Running comprehensive signal analysis...")
        
        # Basic metrics
        snr = self.calculate_snr(original_signal, processed_signal)
        correlation = self.calculate_correlation(original_signal, processed_signal)
        evm = self.calculate_evm(original_signal, processed_signal)
        
        # Signal quality
        original_rms = np.sqrt(np.mean(original_signal ** 2))
        processed_rms = np.sqrt(np.mean(processed_signal ** 2))
        
        # Spectral analysis
        spectrum = self.analyze_spectrum(processed_signal)
        
        # Impairments
        impairments = self.detect_signal_impairments(processed_signal)
        
        # THD and SINAD
        thd = self.calculate_thd(processed_signal)
        sinad = self.calculate_sinad(processed_signal)
        
        # PAPR and Crest Factor
        papr = self.calculate_papr(processed_signal)
        crest_factor = self.calculate_crest_factor(processed_signal)
        
        # Calculate MSE and RMSE
        min_len = min(len(original_signal), len(processed_signal))
        mse = np.mean((original_signal[:min_len] - processed_signal[:min_len]) ** 2)
        rmse = np.sqrt(mse)
        
        report = {
            'snr_db': float(snr),
            'evm_percent': float(evm),
            'correlation': correlation,
            'mse': float(mse),
            'rmse': float(rmse),
            'thd_percent': float(thd),
            'sinad_db': float(sinad),
            'papr_db': float(papr),
            'crest_factor_db': float(crest_factor),
            'original_rms': float(original_rms),
            'processed_rms': float(processed_rms),
            'spectrum': spectrum,
            'impairments': impairments,
            'quality_score': self._calculate_quality_score(snr, thd, correlation['pearson_correlation'])
        }
        
        print(f"✅ Analysis complete")
        print(f"   SNR: {snr:.2f} dB")
        print(f"   Correlation: {correlation['pearson_correlation']:.4f}")
        print(f"   THD: {thd:.2f}%")
        
        return report
    
    def _calculate_quality_score(
        self,
        snr: float,
        thd: float,
        correlation: float
    ) -> float:
        """
        Calculate overall quality score (0-100)
        
        Args:
            snr: Signal-to-Noise Ratio in dB
            thd: Total Harmonic Distortion in %
            correlation: Correlation coefficient
        
        Returns:
            Quality score (0-100)
        """
        # SNR component (0-40 points)
        snr_score = min(40, max(0, snr * 2))
        
        # THD component (0-30 points) - lower is better
        thd_score = max(0, 30 - thd * 3)
        
        # Correlation component (0-30 points)
        correlation_score = max(0, correlation * 30)
        
        total_score = snr_score + thd_score + correlation_score
        
        return float(max(0, min(100, total_score)))
    
    def generate_report(self, analysis_results: Dict) -> str:
        """
        Generate human-readable analysis report
        
        Args:
            analysis_results: Results from comprehensive_analysis
        
        Returns:
            Formatted report string
        """
        report = "=" * 60 + "\n"
        report += "           SIGNAL ANALYSIS REPORT\n"
        report += "=" * 60 + "\n\n"
        
        report += "OVERALL QUALITY\n"
        report += "-" * 60 + "\n"
        report += f"Quality Score: {analysis_results['quality_score']:.2f}/100\n\n"
        
        report += "SIGNAL METRICS\n"
        report += "-" * 60 + "\n"
        report += f"SNR:              {analysis_results['snr_db']:.2f} dB\n"
        report += f"EVM:              {analysis_results['evm_percent']:.2f}%\n"
        report += f"Correlation:      {analysis_results['correlation']['pearson_correlation']:.4f}\n"
        report += f"RMSE:             {analysis_results['rmse']:.6f}\n\n"
        
        report += "DISTORTION METRICS\n"
        report += "-" * 60 + "\n"
        report += f"THD:              {analysis_results['thd_percent']:.2f}%\n"
        report += f"SINAD:            {analysis_results['sinad_db']:.2f} dB\n"
        report += f"PAPR:             {analysis_results['papr_db']:.2f} dB\n"
        report += f"Crest Factor:     {analysis_results['crest_factor_db']:.2f} dB\n\n"
        
        report += "IMPAIRMENTS DETECTED\n"
        report += "-" * 60 + "\n"
        for impairment, detected in analysis_results['impairments'].items():
            status = "YES" if detected else "NO"
            report += f"{impairment.replace('_', ' ').title():<20} {status}\n"
        
        report += "\n" + "=" * 60 + "\n"
        
        return report