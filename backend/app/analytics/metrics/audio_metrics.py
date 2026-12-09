from dataclasses import dataclass

import librosa
import numpy as np
from extraction.audio.config import AudioFeatures


@dataclass
class AudioMetrics:
    timestamps: np.ndarray
    volume: np.ndarray
    pitch: np.ndarray
    non_silent_intervals: np.ndarray  # seconds, on the shared timeline
    start_time: float
    end_time: float


class AudioMetricsCalculator:
    def calculate(self, features: AudioFeatures, start_time: float = 0.0) -> AudioMetrics:
        volume = self._calculate_volume(features.rms)
        pitch = self._calculate_pitch(features.pitch)
        if len(volume) != len(pitch):
            raise ValueError('Audio feature lengths differ')
        return AudioMetrics(
            timestamps=start_time + np.arange(len(volume)) * features.hop_length / features.sample_rate,
            volume=volume,
            pitch=pitch,
            non_silent_intervals=start_time + np.asarray(features.non_silent_intervals, dtype=float).reshape(-1, 2) / features.sample_rate,
            start_time=start_time,
            end_time=start_time + features.total_samples / features.sample_rate,
        )

    def _calculate_volume(self, rms: np.ndarray) -> np.ndarray:
        values = np.full(rms.shape, np.nan)
        valid = np.isfinite(rms) & (rms > 0)
        if valid.any():
            values[valid] = librosa.amplitude_to_db(rms[valid], ref=1.0, top_db=None)
        return values

    def _calculate_pitch(self, pitch: np.ndarray) -> np.ndarray:
        values = np.full(pitch.shape, np.nan)
        valid = np.isfinite(pitch) & (pitch > 0)
        if valid.any():
            values[valid] = librosa.hz_to_midi(pitch[valid])
        return values
