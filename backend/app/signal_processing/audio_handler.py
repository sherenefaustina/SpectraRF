import numpy as np
import warnings
warnings.filterwarnings('ignore')

try:
    import librosa
    import sounddevice as sd
    AUDIO_LIBS_AVAILABLE = True
except ImportError:
    AUDIO_LIBS_AVAILABLE = False
    print("⚠️ Audio libraries not fully available. Some features will be limited.")


class AudioHandler:
    """
    Handles audio file loading, processing, and playback
    """
    
    def __init__(self, sample_rate: int = 44100):
        """
        Initialize audio handler
        
        Args:
            sample_rate: Target sampling rate in Hz
        """
        self.sample_rate = sample_rate
    
    def load_audio(self, file_path: str, target_sr: int = None) -> np.ndarray:
        """
        Load audio file and convert to mono
        
        Args:
            file_path: Path to audio file
            target_sr: Target sample rate (uses class default if None)
        
        Returns:
            Audio signal as numpy array
        """
        if not AUDIO_LIBS_AVAILABLE:
            print("⚠️ Audio libraries not available, returning synthetic signal")
            return self._generate_fallback_signal()
        
        if target_sr is None:
            target_sr = self.sample_rate
        
        try:
            # Load audio with librosa
            audio, sr = librosa.load(file_path, sr=target_sr, mono=True)
            
            print(f"✅ Loaded audio: {file_path}")
            print(f"   Duration: {len(audio)/sr:.2f}s")
            print(f"   Sample rate: {sr} Hz")
            
            return audio
        
        except Exception as e:
            print(f"❌ Error loading audio: {e}")
            return self._generate_fallback_signal()
    
    def save_audio(self, signal: np.ndarray, file_path: str, sr: int = None):
        """
        Save audio signal to file
        
        Args:
            signal: Audio signal
            file_path: Output file path
            sr: Sample rate
        """
        if not AUDIO_LIBS_AVAILABLE:
            print("⚠️ Audio libraries not available, cannot save")
            return
        
        if sr is None:
            sr = self.sample_rate
        
        try:
            import soundfile as sf
            sf.write(file_path, signal, sr)
            print(f"✅ Saved audio: {file_path}")
        except ImportError:
            # Fallback to scipy.io.wavfile
            try:
                from scipy.io import wavfile
                # Normalize to 16-bit integer range
                signal_int = np.int16(signal / np.max(np.abs(signal)) * 32767)
                wavfile.write(file_path, sr, signal_int)
                print(f"✅ Saved audio: {file_path}")
            except Exception as e:
                print(f"❌ Error saving audio: {e}")
    
    def play_audio(self, signal: np.ndarray, blocking: bool = False):
        """
        Play audio signal through speakers
        
        Args:
            signal: Audio signal to play
            blocking: If True, wait for playback to finish
        """
        if not AUDIO_LIBS_AVAILABLE:
            print("⚠️ Audio playback not available")
            return
        
        try:
            # Normalize signal
            signal_normalized = signal / np.max(np.abs(signal))
            
            # Play audio
            sd.play(signal_normalized, self.sample_rate)
            
            if blocking:
                sd.wait()
            
            print(f"🔊 Playing audio ({len(signal)/self.sample_rate:.2f}s)")
        
        except Exception as e:
            print(f"❌ Error playing audio: {e}")
    
    def stop_audio(self):
        """Stop audio playback"""
        try:
            sd.stop()
            print("⏹️ Audio playback stopped")
        except:
            pass
    
    def resample_audio(self, signal: np.ndarray, orig_sr: int, target_sr: int) -> np.ndarray:
        """
        Resample audio to different sample rate
        
        Args:
            signal: Input signal
            orig_sr: Original sample rate
            target_sr: Target sample rate
        
        Returns:
            Resampled signal
        """
        if not AUDIO_LIBS_AVAILABLE:
            return signal
        
        try:
            resampled = librosa.resample(signal, orig_sr=orig_sr, target_sr=target_sr)
            return resampled
        except Exception as e:
            print(f"❌ Resampling error: {e}")
            return signal
    
    def trim_silence(self, signal: np.ndarray, threshold_db: float = -40) -> np.ndarray:
        """
        Trim silence from beginning and end of audio
        
        Args:
            signal: Input audio signal
            threshold_db: Silence threshold in dB
        
        Returns:
            Trimmed signal
        """
        if not AUDIO_LIBS_AVAILABLE:
            return signal
        
        try:
            trimmed, _ = librosa.effects.trim(signal, top_db=abs(threshold_db))
            return trimmed
        except Exception as e:
            print(f"❌ Trimming error: {e}")
            return signal
    
    def normalize_audio(self, signal: np.ndarray, target_db: float = -20) -> np.ndarray:
        """
        Normalize audio to target dB level
        
        Args:
            signal: Input signal
            target_db: Target RMS level in dB
        
        Returns:
            Normalized signal
        """
        # Calculate current RMS
        rms = np.sqrt(np.mean(signal ** 2))
        
        if rms == 0:
            return signal
        
        # Calculate current dB
        current_db = 20 * np.log10(rms)
        
        # Calculate gain needed
        gain_db = target_db - current_db
        gain_linear = 10 ** (gain_db / 20)
        
        # Apply gain
        normalized = signal * gain_linear
        
        # Clip to prevent overflow
        normalized = np.clip(normalized, -1.0, 1.0)
        
        return normalized
    
    def extract_features(self, signal: np.ndarray) -> dict:
        """
        Extract audio features
        
        Args:
            signal: Input audio signal
        
        Returns:
            Dictionary of audio features
        """
        features = {}
        
        # Basic statistics
        features['duration'] = len(signal) / self.sample_rate
        features['max_amplitude'] = float(np.max(np.abs(signal)))
        features['rms'] = float(np.sqrt(np.mean(signal ** 2)))
        features['zero_crossing_rate'] = float(np.mean(librosa.zero_crossings(signal)))
        
        if AUDIO_LIBS_AVAILABLE:
            try:
                # Spectral features
                spectral_centroids = librosa.feature.spectral_centroid(y=signal, sr=self.sample_rate)[0]
                features['spectral_centroid_mean'] = float(np.mean(spectral_centroids))
                
                spectral_rolloff = librosa.feature.spectral_rolloff(y=signal, sr=self.sample_rate)[0]
                features['spectral_rolloff_mean'] = float(np.mean(spectral_rolloff))
                
                # Tempo
                tempo, _ = librosa.beat.beat_track(y=signal, sr=self.sample_rate)
                features['tempo'] = float(tempo)
            
            except Exception as e:
                print(f"⚠️ Some features could not be extracted: {e}")
        
        return features
    
    def apply_effects(
        self,
        signal: np.ndarray,
        effect_type: str,
        **kwargs
    ) -> np.ndarray:
        """
        Apply audio effects
        
        Args:
            signal: Input signal
            effect_type: Type of effect ('echo', 'reverb', 'pitch_shift', etc.)
            **kwargs: Effect parameters
        
        Returns:
            Processed signal
        """
        if not AUDIO_LIBS_AVAILABLE:
            return signal
        
        try:
            if effect_type == 'pitch_shift':
                n_steps = kwargs.get('n_steps', 2)
                shifted = librosa.effects.pitch_shift(
                    signal,
                    sr=self.sample_rate,
                    n_steps=n_steps
                )
                return shifted
            
            elif effect_type == 'time_stretch':
                rate = kwargs.get('rate', 1.5)
                stretched = librosa.effects.time_stretch(signal, rate=rate)
                return stretched
            
            elif effect_type == 'echo':
                delay_samples = int(kwargs.get('delay_ms', 500) * self.sample_rate / 1000)
                decay = kwargs.get('decay', 0.5)
                
                echo_signal = np.zeros(len(signal) + delay_samples)
                echo_signal[:len(signal)] = signal
                echo_signal[delay_samples:delay_samples+len(signal)] += signal * decay
                
                return echo_signal[:len(signal)]
            
            elif effect_type == 'reverb':
                # Simple reverb using multiple delays
                delays = [50, 100, 150, 200]  # ms
                decays = [0.3, 0.25, 0.2, 0.15]
                
                reverb_signal = signal.copy()
                for delay_ms, decay in zip(delays, decays):
                    delay_samples = int(delay_ms * self.sample_rate / 1000)
                    if delay_samples < len(signal):
                        delayed = np.zeros_like(signal)
                        delayed[delay_samples:] = signal[:-delay_samples] * decay
                        reverb_signal += delayed
                
                return reverb_signal
            
            else:
                return signal
        
        except Exception as e:
            print(f"❌ Effect error: {e}")
            return signal
    
    def get_spectrogram(
        self,
        signal: np.ndarray,
        n_fft: int = 2048,
        hop_length: int = 512
    ) -> tuple:
        """
        Generate spectrogram
        
        Args:
            signal: Input signal
            n_fft: FFT window size
            hop_length: Hop length between frames
        
        Returns:
            Tuple of (frequencies, times, spectrogram_db)
        """
        if not AUDIO_LIBS_AVAILABLE:
            return None, None, None
        
        try:
            # Compute STFT
            stft = librosa.stft(signal, n_fft=n_fft, hop_length=hop_length)
            
            # Convert to dB
            spectrogram_db = librosa.amplitude_to_db(np.abs(stft), ref=np.max)
            
            # Time and frequency axes
            times = librosa.frames_to_time(
                np.arange(spectrogram_db.shape[1]),
                sr=self.sample_rate,
                hop_length=hop_length
            )
            frequencies = librosa.fft_frequencies(sr=self.sample_rate, n_fft=n_fft)
            
            return frequencies, times, spectrogram_db
        
        except Exception as e:
            print(f"❌ Spectrogram error: {e}")
            return None, None, None
    
    def _generate_fallback_signal(self, duration: float = 1.0) -> np.ndarray:
        """
        Generate a fallback test signal when audio loading fails
        
        Args:
            duration: Signal duration in seconds
        
        Returns:
            Test signal
        """
        num_samples = int(duration * self.sample_rate)
        t = np.linspace(0, duration, num_samples, endpoint=False)
        
        # Generate multi-tone signal
        signal = (
            0.5 * np.sin(2 * np.pi * 440 * t) +  # A4
            0.3 * np.sin(2 * np.pi * 880 * t) +  # A5
            0.2 * np.sin(2 * np.pi * 1320 * t)   # E6
        )
        
        return signal


def load_audio(file_path: str, sample_rate: int = 44100) -> np.ndarray:
    """
    Convenience function to load audio file
    
    Args:
        file_path: Path to audio file
        sample_rate: Target sample rate
    
    Returns:
        Audio signal
    """
    handler = AudioHandler(sample_rate)
    return handler.load_audio(file_path, sample_rate)


def save_audio(signal: np.ndarray, file_path: str, sample_rate: int = 44100):
    """
    Convenience function to save audio file
    
    Args:
        signal: Audio signal
        file_path: Output file path
        sample_rate: Sample rate
    """
    handler = AudioHandler(sample_rate)
    handler.save_audio(signal, file_path, sample_rate)