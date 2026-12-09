from time import perf_counter

import librosa
import numpy as np

from media.config import SAMPLE_RATE
from extraction.audio.config import (
    AUDIO_HOP_LENGTH,
    WARMUP_AMPLITUDE,
    WARMUP_DURATION_SECONDS,
    WARMUP_FREQUENCY_HZ,
    AudioFeatures,
)
from core.logger import get_logger

logger = get_logger("app.extraction.audio.librosa")


class LibrosaEngine:
    def __init__(self, sample_rate: int = SAMPLE_RATE):
        self.sample_rate = sample_rate

    def warmup(self) -> None:
        logger.info("event=librosa.warmup.start")
        started = perf_counter()

        times = (
            np.arange(round(self.sample_rate * WARMUP_DURATION_SECONDS))
            / self.sample_rate
        )

        audio = (
            WARMUP_AMPLITUDE
            * np.sin(2 * np.pi * WARMUP_FREQUENCY_HZ * times)
        ).astype(np.float32)

        self.extract_features(audio)

        logger.info(
            "event=librosa.warmup.done elapsed_seconds=%.4f",
            perf_counter() - started,
        )

    def rms(self, audio: np.ndarray) -> np.ndarray:
        return librosa.feature.rms(
            y=audio,
            hop_length=AUDIO_HOP_LENGTH,
        )[0]

    def pitch(self, audio: np.ndarray) -> np.ndarray:
        return librosa.yin(
            audio,
            fmin=librosa.note_to_hz("C2"),
            fmax=librosa.note_to_hz("C7"),
            sr=self.sample_rate,
            hop_length=AUDIO_HOP_LENGTH,
        )

    def non_silent_intervals(self, audio: np.ndarray) -> np.ndarray:
        return librosa.effects.split(
            y=audio,
            hop_length=AUDIO_HOP_LENGTH,
        )

    def amplitude_to_db(self, rms: np.ndarray) -> np.ndarray:
        return librosa.amplitude_to_db(
            rms,
            ref=1.0,
            top_db=None,
        )

    def hz_to_midi(self, pitch: np.ndarray) -> np.ndarray:
        return librosa.hz_to_midi(pitch)

    def extract_features(self, audio: np.ndarray) -> AudioFeatures:
        started = perf_counter()

        features = AudioFeatures(
            rms=self.rms(audio),
            pitch=self.pitch(audio),
            non_silent_intervals=self.non_silent_intervals(audio),
            total_samples=int(audio.size),
            sample_rate=self.sample_rate,
            hop_length=AUDIO_HOP_LENGTH,
        )

        logger.debug(
            "event=librosa.extract_features.done samples=%s elapsed_seconds=%.4f",
            audio.size,
            perf_counter() - started,
        )

        return features