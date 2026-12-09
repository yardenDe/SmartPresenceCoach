from dataclasses import replace
import math
import numpy as np
from .audio_metrics import AudioMetrics
from .video_metrics import VideoMetrics
from .audio_statistics import AudioStatisticsCalculator
from .video_statistics import VideoStatisticsCalculator
from .config import Statistics


class StatisticsManager:
    def __init__(self):
        self.audio_calculator = AudioStatisticsCalculator()
        self.video_calculator = VideoStatisticsCalculator()

    def calculate(self, audio: AudioMetrics | None, video: VideoMetrics | None,
                  window_size: float | None = None, *,
                  start_time: float | None = None, end_time: float | None = None) -> list[Statistics]:
        if window_size is not None and (not math.isfinite(window_size) or window_size <= 0):
            raise ValueError('window_size must be positive and finite')
        starts, ends = [], []
        if audio is not None:
            starts.append(audio.start_time)
            ends.append(audio.end_time)
        if video is not None and video.timestamps.size:
            starts.append(float(video.timestamps.min()))
            ends.append(float(video.timestamps.max()))
        if not starts:
            return []
        start = min(starts) if start_time is None else start_time
        end = max(ends) if end_time is None else end_time
        if not math.isfinite(start) or not math.isfinite(end) or end < start:
            raise ValueError('Invalid time bounds')
        windows = self._create_windows(start, end, window_size)
        return [self._calculate_window(audio, video, a, b, i == len(windows)-1)
                for i, (a, b) in enumerate(windows)]

    def _create_windows(self, start, end, size):
        if size is None or start == end:
            return [(start, end)]
        return [(start + i * size, min(start + (i + 1) * size, end))
                for i in range(math.ceil((end - start) / size))
                if start + i * size < end]

    def _mask(self, timestamps, start, end, last):
        return (timestamps >= start) & ((timestamps <= end) if last else (timestamps < end))

    def _slice_audio(self, audio, start, end, last):
        if audio is None:
            return None
        a, b = max(start, audio.start_time), min(end, audio.end_time)
        if b <= a:
            return None
        mask = self._mask(audio.timestamps, a, b, last or b < end)
        intervals = audio.non_silent_intervals.copy()
        intervals[:, 0] = np.maximum(intervals[:, 0], a)
        intervals[:, 1] = np.minimum(intervals[:, 1], b)
        intervals = intervals[intervals[:, 1] > intervals[:, 0]]
        return replace(audio, timestamps=audio.timestamps[mask], volume=audio.volume[mask],
                       pitch=audio.pitch[mask], non_silent_intervals=intervals, start_time=a, end_time=b)

    def _slice_video(self, video, start, end, last):
        if video is None:
            return None
        mask = self._mask(video.timestamps, start, end, last)
        if not mask.any():
            return None
        return replace(video, timestamps=video.timestamps[mask], hand_movement=video.hand_movement[mask],
                       head_direction=video.head_direction[mask], head_movement=video.head_movement[mask],
                       body_movement=video.body_movement[mask])

    def _calculate_window(self, audio, video, start, end, last):
        audio_chunk = self._slice_audio(audio, start, end, last)
        video_chunk = self._slice_video(video, start, end, last)
        return Statistics(start, end,
                          self.audio_calculator.calculate(audio_chunk) if audio_chunk is not None else None,
                          self.video_calculator.calculate(video_chunk) if video_chunk is not None else None)
