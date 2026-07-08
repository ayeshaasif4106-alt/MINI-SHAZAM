import numpy as np
import sounddevice as sd
import soundfile as sf
import config


def record_audio(duration=None, samplerate=None):
    if duration is None:
        duration = config.RECORD_SECONDS
    if samplerate is None:
        samplerate = config.RECORD_SAMPLE_RATE
    print(f"Recording for {duration} seconds...")
    recording = sd.rec(
        int(duration * samplerate),
        samplerate=samplerate,
        channels=1,
        dtype="float32",
    )
    sd.wait()
    recording = recording.flatten()
    print("Recording complete.")
    return recording


def save_recording(audio_array, file_path, samplerate=None):
    if samplerate is None:
        samplerate = config.RECORD_SAMPLE_RATE
    sf.write(file_path, audio_array, samplerate)
