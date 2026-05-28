import logging
import tempfile
import time
import numpy as np
import sounddevice as sd
import soundfile as sf

log = logging.getLogger(__name__)


class Recorder:
    def __init__(self, sample_rate=16000):
        self.sample_rate = sample_rate
        self._frames = []
        self._recording = False
        self._start_time = None

    def start(self):
        self._frames = []
        self._recording = True
        self._start_time = time.time()
        self._stream = sd.InputStream(
            samplerate=self.sample_rate,
            channels=1,
            dtype="float32",
            callback=self._audio_callback,
        )
        self._stream.start()

    def stop(self):
        self._recording = False
        self._stream.stop()
        self._stream.close()

        duration = time.time() - self._start_time if self._start_time else 0

        if duration < 0.5:
            return None, 0

        if not self._frames:
            return None, 0

        audio_data = np.concatenate(self._frames, axis=0)

        rms = float(np.sqrt(np.mean(audio_data ** 2)))
        peak = float(np.max(np.abs(audio_data)))
        device_name = sd.query_devices(sd.default.device[0])["name"]
        log.info(f"Audio stats: RMS={rms:.4f} peak={peak:.4f} mic='{device_name}' samples={len(audio_data)}")

        tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
        sf.write(tmp.name, audio_data, self.sample_rate)
        tmp.close()

        return tmp.name, round(duration, 1)

    def _audio_callback(self, indata, frames, time_info, status):
        if self._recording:
            self._frames.append(indata.copy())
