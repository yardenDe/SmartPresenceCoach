from dataclasses import dataclass

import numpy as np

from extraction.video.config import FrameLandmarks


@dataclass
class VideoMetrics:
    timestamps: np.ndarray
    hand_movement: np.ndarray
    head_direction: np.ndarray
    head_movement: np.ndarray
    body_movement: np.ndarray


class VideoMetricsCalculator:
    def calculate(
        self,
        frames: list[FrameLandmarks],
        timestamps: np.ndarray,
    ) -> VideoMetrics:
        timestamps = np.asarray(timestamps, dtype=float)

        if len(frames) != len(timestamps):
            raise ValueError("Frames and timestamps must have equal length")

        head_direction = self._calculate_head_direction(frames)

        return VideoMetrics(
            timestamps=timestamps,
            hand_movement=self._calculate_hand_movement(frames, timestamps),
            head_direction=head_direction,
            head_movement=self._calculate_head_movement(head_direction, timestamps),
            body_movement=self._calculate_body_movement(frames, timestamps),
        )

    def _calculate_hand_movement(
        self, frames: list[FrameLandmarks], timestamps: np.ndarray,
    ) -> np.ndarray:
        left_wrist = self._get_positions(frames, "left_wrist")
        right_wrist = self._get_positions(frames, "right_wrist")
        left_shoulder = self._get_positions(frames, "left_shoulder")
        right_shoulder = self._get_positions(frames, "right_shoulder")

        left_speed = self._calculate_speed(left_wrist - left_shoulder, timestamps)
        right_speed = self._calculate_speed(right_wrist - right_shoulder, timestamps)

        return (left_speed + right_speed) / 2

    def _calculate_head_direction(
        self, frames: list[FrameLandmarks],
    ) -> np.ndarray:
        left_ear = self._get_positions(frames, "left_ear")
        right_ear = self._get_positions(frames, "right_ear")
        direction = left_ear - right_ear

        return np.degrees(np.arctan2(direction[:, 2], direction[:, 0]))

    def _calculate_head_movement(
        self, head_direction: np.ndarray, timestamps: np.ndarray,
    ) -> np.ndarray:
        differences = np.diff(head_direction)
        differences = (differences + 180) % 360 - 180

        return self._divide_by_time(np.abs(differences), timestamps)

    def _calculate_body_movement(
        self, frames: list[FrameLandmarks], timestamps: np.ndarray,
    ) -> np.ndarray:
        left_shoulder = self._get_positions(frames, "left_shoulder")
        right_shoulder = self._get_positions(frames, "right_shoulder")
        shoulder_center = (left_shoulder + right_shoulder) / 2

        landmarks = (
            "left_hip",
            "right_hip",
            "left_knee",
            "right_knee",
        )

        speeds = []
        for name in landmarks:
            positions = self._get_positions(frames, name)
            relative_positions = positions - shoulder_center
            speeds.append(self._calculate_speed(relative_positions, timestamps))

        return np.mean(speeds, axis=0)

    def _calculate_speed(
        self, positions: np.ndarray, timestamps: np.ndarray,
    ) -> np.ndarray:
        differences = np.diff(positions, axis=0)
        distances = np.linalg.norm(differences, axis=1)

        return self._divide_by_time(distances, timestamps)

    def _divide_by_time(
        self, values: np.ndarray, timestamps: np.ndarray,
    ) -> np.ndarray:
        time_differences = np.diff(timestamps)
        result = np.full(len(timestamps), np.nan)

        np.divide(
            values,
            time_differences,
            out=result[1:],
            where=time_differences > 0,
        )

        return result

    def _get_positions(
        self, frames: list[FrameLandmarks], name: str,
    ) -> np.ndarray:
        points = [getattr(frame, name) for frame in frames]

        return np.array([
            [point.x, point.y, point.z]
            for point in points
        ], dtype=float).reshape(-1, 3)
