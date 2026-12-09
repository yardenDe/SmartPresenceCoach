import numpy as np

from extraction.audio.config import AudioFeatures
from extraction.audio.librosa_engine import LibrosaEngine


class AudioMetricsCalculator:
    def __init__(self, engine: LibrosaEngine):
        self.engine = engine

    def calculate(
        self,
        features: AudioFeatures,
    ) -> dict[str, np.ndarray]:

        return {
            "volume": self._calculate_volume(features.rms),
            "pitch": self._calculate_pitch(features.pitch),
        }

    def _calculate_volume(self, rms: np.ndarray) -> np.ndarray:
        values = np.full(rms.shape, np.nan)
        valid = np.isfinite(rms) & (rms > 0)

        if valid.any():
            values[valid] = self.engine.amplitude_to_db(rms[valid])

        return values

    def _calculate_pitch(self, pitch: np.ndarray) -> np.ndarray:
        values = np.full(pitch.shape, np.nan)
        valid = np.isfinite(pitch) & (pitch > 0)

        if valid.any():
            values[valid] = self.engine.hz_to_midi(pitch[valid])

        return values