import numpy as np
import librosa
from scipy.ndimage import maximum_filter
from scipy.ndimage import generate_binary_structure
from scipy.ndimage import label
import hashlib
import config


def load_audio(file_path, sr=None, max_duration=None):
    if sr is None:
        sr = config.SAMPLE_RATE
    y, _ = librosa.load(file_path, sr=sr, mono=True)
    if max_duration is not None:
        max_len = int(max_duration * sr)
        if len(y) > max_len:
            y = y[:max_len]
    return y


def compute_spectrogram(y):
    S = librosa.stft(y, n_fft=config.FFT_WINDOW_SIZE, hop_length=config.HOP_LENGTH)
    S_log = librosa.amplitude_to_db(np.abs(S), ref=np.max)
    return S_log


def get_peaks(spec):
    struct = generate_binary_structure(2, 1)
    neighborhood = np.ones((config.PEAK_BOX_SIZE, config.PEAK_BOX_SIZE))
    local_max = maximum_filter(spec, footprint=neighborhood) == spec
    threshold = spec.max() + config.PEAK_THRESHOLD_DB
    background = spec < threshold
    local_max[background] = False
    labeled, _ = label(local_max, structure=struct)
    peaks = []
    for i in range(1, labeled.max() + 1):
        ys, xs = np.where(labeled == i)
        if len(ys) == 0:
            continue
        idx = np.argmax(spec[ys, xs])
        peaks.append((int(xs[idx]), int(ys[idx])))
    return peaks


def generate_hashes(peaks):
    hashes = []
    for i, (t1, f1) in enumerate(peaks):
        for j in range(i + 1, min(i + config.FAN_VALUE, len(peaks))):
            t2, f2 = peaks[j]
            delta_t = t2 - t1
            if delta_t < config.MIN_HASH_TIME_DELTA or delta_t > config.MAX_HASH_TIME_DELTA:
                continue
            hash_input = f"{f1}|{f2}|{delta_t}"
            h = hashlib.sha1(hash_input.encode()).hexdigest()[:20]
            hashes.append((h, t1))
    return hashes


def fingerprint(file_path, max_duration=None):
    y = load_audio(file_path, max_duration=max_duration)
    spec = compute_spectrogram(y)
    peaks = get_peaks(spec)
    hashes = generate_hashes(peaks)
    return hashes


def fingerprint_from_array(audio_array):
    spec = compute_spectrogram(audio_array)
    peaks = get_peaks(spec)
    hashes = generate_hashes(peaks)
    return hashes
