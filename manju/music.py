from __future__ import annotations

import math
import struct
import wave
from pathlib import Path


CHORDS = (
    (130.81, 164.81, 196.00),
    (110.00, 130.81, 164.81),
    (87.31, 110.00, 130.81),
    (98.00, 123.47, 146.83),
)


def generate_ambient_bgm(
    output_path: Path,
    *,
    duration_s: float,
    sample_rate: int = 24_000,
) -> Path:
    """Generate a deterministic, original ambient bed without external assets."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    total_frames = max(1, round(duration_s * sample_rate))
    chord_seconds = 8.0
    note_seconds = 4.0
    chunk_size = 4096

    with wave.open(str(output_path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        for start in range(0, total_frames, chunk_size):
            samples = bytearray()
            stop = min(total_frames, start + chunk_size)
            for frame in range(start, stop):
                t = frame / sample_rate
                chord_index = int(t // chord_seconds)
                chord = CHORDS[chord_index % len(CHORDS)]
                chord_phase = t % chord_seconds
                fade = min(
                    1.0,
                    chord_phase / 1.2,
                    (chord_seconds - chord_phase) / 1.2,
                )
                pad = sum(
                    math.sin(2 * math.pi * frequency * t)
                    + 0.22 * math.sin(2 * math.pi * frequency * 2 * t)
                    for frequency in chord
                ) / (len(chord) * 1.22)

                note_phase = t % note_seconds
                note = (
                    chord[(chord_index + int(t // note_seconds)) % len(chord)]
                    * 2
                )
                bell = (
                    math.sin(2 * math.pi * note * t)
                    + 0.35 * math.sin(2 * math.pi * note * 2.01 * t)
                ) * math.exp(-1.35 * note_phase)

                value = 0.16 * fade * pad + 0.055 * bell
                value *= min(1.0, t / 2.0, (duration_s - t) / 3.0)
                pcm = max(-32767, min(32767, round(value * 32767)))
                samples.extend(struct.pack("<h", pcm))
            wav.writeframesraw(samples)
    return output_path
