"""
Speech-to-Text Module using SpeechRecognition
Fallback to SoundDevice if PyAudio is not available
"""
import speech_recognition as sr
import sys
import os
import time
import tempfile
import numpy as np

# Try importing sounddevice for fallback
try:
    import sounddevice as sd
    import soundfile as sf
    SD_AVAILABLE = True
except ImportError:
    SD_AVAILABLE = False

try:
    from utils.logger import logger
except ImportError:
    import logging
    logger = logging.getLogger("Listener")

class Listener:
    def __init__(self):
        logger.info("Initializing Listener...")
        self.use_mic = False
        self.method = None  # 'pyaudio' or 'sounddevice'
        self.recognizer = sr.Recognizer()
        self.microphone = None
        
        # Optimize key parameters for better hearing
        self.recognizer.energy_threshold = 400  # Will be auto-adjusted
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.dynamic_energy_adjustment_damping = 0.15
        self.recognizer.dynamic_energy_ratio = 1.5
        self.recognizer.pause_threshold = 1.2  # Wait longer before cutting off (was defaults 0.8)
        self.recognizer.phrase_threshold = 0.3 # Min seconds to be considered speech
        self.recognizer.non_speaking_duration = 0.5
        
        # 1. Try PyAudio (Standard)
        try:
            self.microphone = sr.Microphone()
            # Auto-calibrate on startup
            with self.microphone as source:
                print("Calibrating microphone for ambient noise... (1s)")
                self.recognizer.adjust_for_ambient_noise(source, duration=1.0)
                print(f"Calibration complete. Energy threshold: {self.recognizer.energy_threshold}")
            print("✓ Done")
            self.use_mic = True
            self.method = 'pyaudio'
            print("✓ Voice input enabled (PyAudio)")
            return
        except (OSError, AttributeError) as e:
            print(f"Standard microphone init failed: {e}")
        
        # 2. Try SoundDevice (Fallback)
        if SD_AVAILABLE:
            try:
                # Test if we can query devices
                devices = sd.query_devices(kind='input')
                if not devices:
                    raise OSError("No input devices found via SoundDevice")
                
                self.use_mic = True
                self.method = 'sounddevice'
                print("✓ Voice input enabled (SoundDevice Fallback)")
                logger.info("Voice input enabled via SoundDevice.")
                # SoundDevice doesn't need 'calibration' in the same way, 
                # but we'll set a standard threshold
                self.energy_threshold = 0.01 
            except Exception as e:
                print(f"SoundDevice init failed: {e}")
                logger.error(f"SoundDevice init failed: {e}")
        
        if not self.use_mic:
            print("✗ No microphone available. Switched to TEXT INPUT mode.")
            logger.warning("No microphone available. Switched to Text Mode.")

    def listen(self):
        """
        Listen for voice input and return text (or use input() fallback)
        """
        # Text input fallback
        if not self.use_mic:
            try:
                text = input("You (Text): ")
                return text.lower().strip() if text else None
            except (EOFError, KeyboardInterrupt):
                return None
        
        if self.method == 'pyaudio':
            return self._listen_pyaudio()
        elif self.method == 'sounddevice':
            return self._listen_sounddevice()
            
    def _listen_pyaudio(self):
        try:
            with self.microphone as source:
                print("🎤 Listening...", end=" ")
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
                print("recognizing...", end=" ")
                text = self.recognizer.recognize_google(audio)
                print(f"✓ Heard: '{text}'")
                return text.lower().strip()
        except (sr.WaitTimeoutError, sr.UnknownValueError, sr.RequestError):
            return None
        except Exception:
            return None

    def _listen_sounddevice(self):
        print("🎤 Listening...", end=" ", flush=True)
        
        fs = 44100  # Sample rate
        block_duration = 0.1 # 100ms blocks
        block_size = int(fs * block_duration)
        
        # VAD Parameters
        silence_threshold = 0.02 # Adjust based on mic sensitivity
        silence_duration = 2.0   # Stop after 2 seconds of silence
        max_duration = 10.0      # Hard limit
        
        recording = []
        silent_chunks = 0
        has_spoken = False
        
        try:
            with sd.InputStream(samplerate=fs, channels=1, dtype='float32') as stream:
                start_time = time.time()
                
                while (time.time() - start_time) < max_duration:
                    chunk, _ = stream.read(block_size)
                    recording.append(chunk)
                    
                    # Calculate volume (RMS)
                    volume = np.sqrt(np.mean(chunk**2))
                    
                    if volume > silence_threshold:
                        if not has_spoken:
                            print("🎵", end="", flush=True) # Icon when speech detected
                        has_spoken = True
                        silent_chunks = 0
                    elif has_spoken:
                        silent_chunks += 1
                        
                    # Stop if silence after speech
                    if has_spoken and (silent_chunks * block_duration) > silence_duration:
                        break
                        
                    # Stop if no speech for too long (initial timeout)
                    if not has_spoken and (time.time() - start_time) > 5.0:
                        break
            
            print("processing...", end=" ", flush=True)
            
            if not has_spoken:
                return None
                
            # Concatenate recording
            full_recording = np.concatenate(recording, axis=0)
            
            # Save to temp file
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
                sf.write(tmp_file.name, full_recording, fs)
                tmp_filename = tmp_file.name
            
            # Process with SpeechRecognition
            with sr.AudioFile(tmp_filename) as source:
                audio = self.recognizer.record(source)
                try:
                    text = self.recognizer.recognize_google(audio)
                    print(f"✓ Heard: '{text}'")
                    result = text.lower().strip()
                except sr.UnknownValueError:
                    print("?", end=" ")
                    result = None
                except sr.RequestError:
                    print("Network Error", end=" ")
                    result = None
            
            # Cleanup
            try:
                os.remove(tmp_filename)
            except:
                pass
                
            return result

        except Exception as e:
            print(f"Error in SD Listen: {e}")
            return None

if __name__ == "__main__":
    l = Listener()
    print("Testing listener...")
    res = l.listen()
    print(f"Result: {res}")
