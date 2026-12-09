import numpy as np
from .audio_metrics import AudioMetrics
from .config import AudioStatistics


class AudioStatisticsCalculator:
    def calculate(self, metrics: AudioMetrics) -> AudioStatistics:
        volume = metrics.volume[np.isfinite(metrics.volume)]
        pitch = metrics.pitch[np.isfinite(metrics.pitch)]
        return AudioStatistics(
            average_volume=float(np.mean(volume)) if volume.size else None,
            volume_variation=float(np.std(volume)) if volume.size else None,
            pitch_variation=float(np.std(pitch)) if pitch.size else None,
            pause_ratio=self._calculate_pause_ratio(metrics),
        )

    def _calculate_pause_ratio(self, metrics: AudioMetrics) -> float | None:
        duration = metrics.end_time - metrics.start_time
        if duration <= 0:
            return None
        intervals = metrics.non_silent_intervals
        lengths = np.maximum(0, np.minimum(intervals[:, 1], metrics.end_time) - np.maximum(intervals[:, 0], metrics.start_time))
        return float(np.clip(1 - lengths.sum() / duration, 0, 1))
