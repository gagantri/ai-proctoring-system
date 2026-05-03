"""
Audio Detection Module
macOS Compatible — uses sounddevice (replaces winsound/pyaudio)
"""
import threading
import time
import numpy as np

try:
    import sounddevice as sd
    AUDIO_AVAILABLE = True
except (ImportError, OSError):
    AUDIO_AVAILABLE = False


class AudioMonitor:
    def __init__(self, threshold=0.02, sample_rate=44100):
        self.threshold = threshold
        self.sample_rate = sample_rate
        self.is_running = False
        self.noise_detected = False
        self.noise_level = 0.0
        self.callbacks = []
        self._thread = None

    def add_callback(self, fn):
        self.callbacks.append(fn)

    def _audio_callback(self, indata, frames, time_info, status):
        volume = float(np.linalg.norm(indata) / frames)
        self.noise_level = round(volume, 4)
        if volume > self.threshold:
            self.noise_detected = True
            for cb in self.callbacks:
                cb({"type": "NOISE", "level": volume, "timestamp": time.time()})
        else:
            self.noise_detected = False

    def start(self):
        if not AUDIO_AVAILABLE:
            print("[AudioMonitor] sounddevice not available — audio monitoring disabled")
            return False
        try:
            self._stream = sd.InputStream(
                callback=self._audio_callback,
                samplerate=self.sample_rate,
                channels=1,
                blocksize=1024
            )
            self._stream.start()
            self.is_running = True
            return True
        except Exception as e:
            print(f"[AudioMonitor] Could not start: {e}")
            return False

    def stop(self):
        if hasattr(self, "_stream") and self._stream:
            try:
                self._stream.stop()
                self._stream.close()
            except:
                pass
        self.is_running = False

    def get_status(self):
        return {
            "running": self.is_running,
            "noise_detected": self.noise_detected,
            "noise_level": self.noise_level,
            "available": AUDIO_AVAILABLE
        }


def play_alert_beep():
    """Cross-platform alert sound using numpy + sounddevice"""
    if not AUDIO_AVAILABLE:
        return
    try:
        sample_rate = 44100
        duration = 0.3
        freq = 880
        t = np.linspace(0, duration, int(sample_rate * duration))
        wave = 0.3 * np.sin(2 * np.pi * freq * t).astype(np.float32)
        sd.play(wave, sample_rate)
        sd.wait()
    except:
        pass
