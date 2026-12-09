from dataclasses import dataclass


@dataclass
class AudioStatistics:
    average_volume: float | None
    volume_variation: float | None
    pitch_variation: float | None
    pause_ratio: float | None


@dataclass
class VideoStatistics:
    average_hand_movement: float | None
    hand_movement_variation: float | None
    average_head_movement: float | None
    head_movement_variation: float | None
    average_body_movement: float | None
    body_movement_variation: float | None
    average_head_direction: float | None


@dataclass
class Statistics:
    start_time: float
    end_time: float
    audio: AudioStatistics | None
    video: VideoStatistics | None
