import numpy as np
from .video_metrics import VideoMetrics
from .config import VideoStatistics


class VideoStatisticsCalculator:
    def calculate(self, metrics: VideoMetrics) -> VideoStatistics:
        return VideoStatistics(
            average_hand_movement=self._mean(metrics.hand_movement),
            hand_movement_variation=self._std(metrics.hand_movement),
            average_head_movement=self._mean(metrics.head_movement),
            head_movement_variation=self._std(metrics.head_movement),
            average_body_movement=self._mean(metrics.body_movement),
            body_movement_variation=self._std(metrics.body_movement),
            average_head_direction=self._direction(metrics.head_direction),
        )

    def _mean(self, values: np.ndarray) -> float | None:
        values = values[np.isfinite(values)]
        return float(np.mean(values)) if values.size else None

    def _std(self, values: np.ndarray) -> float | None:
        values = values[np.isfinite(values)]
        return float(np.std(values)) if values.size else None

    def _direction(self, values: np.ndarray) -> float | None:
        values = np.radians(values[np.isfinite(values)])
        if not values.size:
            return None
        x, y = np.cos(values).mean(), np.sin(values).mean()
        if np.hypot(x, y) < 1e-12:
            return None
        return float(np.degrees(np.arctan2(y, x)))
