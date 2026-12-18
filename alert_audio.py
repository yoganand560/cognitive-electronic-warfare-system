import io
import math
import struct
import wave
from functools import lru_cache
from typing import Literal


SAMPLE_RATE = 22050
GAP_SECONDS = 0.05
TONE_PATTERNS: dict[str, tuple[tuple[float, float], ...]] = {
    "alert": (
        (760, 0.22),
        (1040, 0.22),
        (760, 0.22),
        (1040, 0.22),
        (760, 0.22),
        (1040, 0.22),
    ),
    "counter": ((620, 0.13), (1040, 0.13)),
}


def live_detection_sound_type(
    source: str, decision: str
) -> Literal["alert", "counter"] | None:
    if source != "GNU Radio ZMQ":
        return None
    if decision == "ALERT":
        return "alert"
    if decision == "COUNTER":
        return "counter"
    return None


def is_new_sound(
    sound_type: Literal["alert", "counter"] | None,
    previous_sound_type: Literal["alert", "counter"] | None,
) -> bool:
    return sound_type is not None and sound_type != previous_sound_type


def beep_duration(sound_type: Literal["alert", "counter"]) -> float:
    pattern = TONE_PATTERNS[sound_type]
    return sum(duration for _, duration in pattern) + GAP_SECONDS * (len(pattern) - 1)


@lru_cache(maxsize=2)
def beep_wav(sound_type: Literal["alert", "counter"]) -> bytes:
    pattern = TONE_PATTERNS[sound_type]
    pcm = bytearray()
    gap_samples = round(SAMPLE_RATE * GAP_SECONDS)

    for tone_index, (frequency, duration) in enumerate(pattern):
        frame_count = round(SAMPLE_RATE * duration)
        for sample_index in range(frame_count):
            elapsed = sample_index / SAMPLE_RATE
            envelope = min(1.0, elapsed / 0.01, (duration - elapsed) / 0.025)
            sample = 0.78 * max(0.0, envelope) * math.sin(2 * math.pi * frequency * elapsed)
            pcm.extend(struct.pack("<h", round(sample * 32767)))
        if tone_index < len(pattern) - 1:
            pcm.extend(b"\x00\x00" * gap_samples)

    output = io.BytesIO()
    with wave.open(output, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(SAMPLE_RATE)
        wav.writeframes(pcm)
    return output.getvalue()
