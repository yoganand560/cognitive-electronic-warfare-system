import struct
import wave
from io import BytesIO

from alert_audio import beep_duration, beep_wav, is_new_sound, live_detection_sound_type


def test_sounds_only_for_live_counter_and_alert_decisions():
    assert live_detection_sound_type("GNU Radio ZMQ", "ALERT") == "alert"
    assert live_detection_sound_type("GNU Radio ZMQ", "COUNTER") == "counter"
    assert live_detection_sound_type("GNU Radio ZMQ", "MONITOR") is None
    for source in ("Simulation", "File replay"):
        assert live_detection_sound_type(source, "ALERT") is None
        assert live_detection_sound_type(source, "COUNTER") is None


def test_sound_only_plays_when_live_decision_changes():
    assert is_new_sound("counter", None)
    assert not is_new_sound("counter", "counter")
    assert is_new_sound("alert", "counter")
    assert not is_new_sound(None, "alert")


def test_counter_and_alert_have_distinct_playable_tones():
    alert = beep_wav("alert")
    counter = beep_wav("counter")
    with wave.open(BytesIO(alert)) as alert_wav, wave.open(BytesIO(counter)) as counter_wav:
        assert alert_wav.getnchannels() == counter_wav.getnchannels() == 1
        assert alert_wav.getframerate() == counter_wav.getframerate() == 22050
        assert alert_wav.getnframes() > counter_wav.getnframes()
        alert_samples = struct.unpack(f"<{alert_wav.getnframes()}h", alert_wav.readframes(alert_wav.getnframes()))
        counter_samples = struct.unpack(
            f"<{counter_wav.getnframes()}h", counter_wav.readframes(counter_wav.getnframes())
        )
    assert max(map(abs, alert_samples)) > 24000
    assert max(map(abs, counter_samples)) > 24000
    assert alert != counter
    assert beep_duration("alert") > beep_duration("counter")
