"""Outils sur les sons : un son est un tableau numpy mono (float32) à RATE échantillons par seconde."""
import subprocess
from pathlib import Path

import numpy as np

RATE = 44100
SOURCES = Path(__file__).resolve().parent.parent / "sources"


def source(name):
    """Le son `paquet/fichier` (sans extension) de art/audio/sources, sans ses silences."""
    path = next(SOURCES.glob(name + ".*"))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(RATE), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return trim(np.frombuffer(raw, np.float32).copy())


def trim(sound, floor=0.02):
    loud = np.where(np.abs(sound) > np.abs(sound).max() * floor)[0]
    return sound[max(0, loud[0] - 40):loud[-1] + 1]


def seconds(duration):
    return int(duration * RATE)


def silence(duration):
    return np.zeros(seconds(duration), np.float32)


def running_power(sound, window):
    """Puissance moyenne sur une fenêtre glissante de `window` échantillons."""
    total = np.concatenate([[0.0], np.cumsum(sound.astype(np.float64) ** 2)])
    return (total[window:] - total[:-window]) / window


def band(sound, low=0.0, high=RATE / 2):
    """Garde les fréquences de `low` à `high` (Hz), pentes douces d'environ 12 dB par octave."""
    size = 2 ** int(np.ceil(np.log2(len(sound) + RATE // 4)))  # puissance de deux : calcul rapide
    spectrum = np.fft.rfft(sound, size)
    freq = np.maximum(np.fft.rfftfreq(size, 1 / RATE), 1.0)
    gain = 1.0 / np.sqrt(1.0 + (freq / high) ** 4)
    if low > 0.0:
        gain = gain / np.sqrt(1.0 + (low / freq) ** 4)
    return np.fft.irfft(spectrum * gain)[:len(sound)].astype(np.float32)


def pitch(sound, factor):
    """Plus aigu et plus court (> 1), ou plus grave et plus long (< 1)."""
    at = np.arange(0, len(sound) - 1, factor)
    return np.interp(at, np.arange(len(sound)), sound).astype(np.float32)


def fade(sound, start=0.002, end=0.03):
    shaped = sound.copy()
    a, b = min(len(sound), seconds(start)), min(len(sound) // 3, seconds(end))
    shaped[:a] *= np.linspace(0, 1, a)
    shaped[len(sound) - b:] *= np.linspace(1, 0, b) ** 2
    return shaped


def cut(sound, duration, end=0.05):
    return fade(sound[:seconds(duration)], 0.0, end)


def level(sound, db):
    """Amène le passage le plus fort (sur 50 ms) à `db`, sans dépasser le maximum."""
    window = min(len(sound), seconds(0.05))
    power = running_power(sound, window).max()
    return limit(sound * (10 ** (db / 20) / np.sqrt(power + 1e-12)))


def limit(sound, top=0.89):
    """Arrondit les pointes au-dessus de 60 % du maximum, au lieu de les couper net."""
    knee = top * 0.6
    size = np.abs(sound)
    soft = knee + (top - knee) * np.tanh((size - knee) / (top - knee))
    return np.where(size > knee, np.sign(sound) * soft, sound).astype(np.float32)


def mix(*layers):
    """Superpose des couches (son, volume, retard en secondes)."""
    total = np.zeros(max(len(s) + seconds(at) for s, _gain, at in layers), np.float32)
    for sound, gain, at in layers:
        total[seconds(at):seconds(at) + len(sound)] += sound * gain
    return total


def loop(sound, overlap=1.0):
    """Une boucle sans raccord audible : la fin est fondue dans le début."""
    n = seconds(overlap)
    ramp = np.linspace(0, 1, n, dtype=np.float32)
    looped = sound[:-n].copy()
    looped[:n] = looped[:n] * np.sqrt(ramp) + sound[-n:] * np.sqrt(1 - ramp)
    return looped


def even(sound, window=1.5):
    """Aplanit les grandes variations de volume d'une ambiance."""
    n = seconds(window)
    size = np.sqrt(running_power(np.pad(sound, (n // 2, n - n // 2 - 1), "reflect"), n) + 1e-9)
    return (sound * (np.median(size) / np.maximum(size, np.median(size) * 0.4))).astype(np.float32)


def write(sound, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(RATE), "-ac", "1", "-i", "-",
                    "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact",
                    "-c:a", "libvorbis", "-q:a", "5", str(path)],
                   input=sound.astype("<f4").tobytes(), check=True)
