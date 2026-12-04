"""One frame clock for baking a new world and encoding its soundtrack."""

from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class WorldTimeline:
    frames: int
    fps: int
    land: float
    lift: float
    bpm: float
    ending: str

    @property
    def duration(self):
        return self.frames / self.fps


def read_timeline(config):
    if not isinstance(config, dict) or not isinstance(config.get("timeline", {}), dict):
        raise ValueError("The world configuration and timeline must be JSON objects.")
    clock = config.get("timeline", {})
    fps = clock.get("fps", 24)
    if type(fps) is not int or not 1 <= fps <= 32767:
        raise ValueError("timeline.fps must be a positive integer supported by Blender.")

    def number(key, default):
        value = clock.get(key, default)
        if type(value) not in (int, float) or not isfinite(value):
            raise ValueError(f"timeline.{key} must be a finite number.")
        return value

    frames = round(number("duration", 22) * fps)
    land = number("land", 1.038)
    bpm = number("bpm", 104)
    if bpm <= 0 or not 0 < land < (frames - 1) / fps:
        raise ValueError("Leave playback time after landing and choose a positive bpm.")
    ending = clock.get("ending", "lift" if "lift" in clock else "hold")
    if ending not in ("lift", "hold"):
        raise ValueError("timeline.ending must be 'hold' or 'lift'.")
    duration = frames / fps
    lift = duration
    if ending == "lift":
        lift = number("lift", duration - 2.5)
        if not land < lift < duration - .6:
            raise ValueError("Leave time for playback and the needle return.")
    return WorldTimeline(frames, fps, land, lift, bpm, ending)
