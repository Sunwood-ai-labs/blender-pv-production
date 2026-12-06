"""Deterministic 120 BPM music, water and visual cue mix."""
import argparse
import math
from pathlib import Path
import wave

import numpy as np

RATE = 48000
DURATION = 20
CUTS = (0, 3, 5.5, 7, 8.5, 10, 13, 15.5)
CUES = (( "sweep rise", 1.5, 88, .038), ("forward white cue", 2.0, 576, .055),
        ("wireframe to clay", 7.0, 389, .047), ("clay to final", 8.5, 480, .047),
        ("aft red cue", 13.5, 280, .047))


def synthesize(output):
    mix = np.zeros((RATE * DURATION, 2), dtype=np.float64)

    def add(start, signal, pan=0):
        first = round(start * RATE)
        values = signal[:len(mix) - first]
        mix[first:first + len(values), 0] += values * math.sqrt((1 - pan) / 2)
        mix[first:first + len(values), 1] += values * math.sqrt((1 + pan) / 2)

    def time(length):
        return np.arange(int(RATE * length)) / RATE

    def tone(pitch):
        return 440 * 2 ** ((pitch - 69) / 12)

    rng = np.random.default_rng(61206)
    tau = 2 * np.pi
    pad_notes = ((38, 45, 52, 57), (34, 41, 48, 53), (36, 43, 50, 55), (38, 45, 52, 57))
    for block, chord in enumerate(pad_notes):
        for voice, note in enumerate(chord):
            t = time(5.9)
            freq = tone(note)
            envelope = np.sin(np.pi * np.minimum(t / 5.9, 1)) ** 1.65
            modulation = np.sin(tau * 0.21 * t + voice)
            body = np.sin(tau * freq * t + .09 * modulation)
            body += .22 * np.sin(tau * freq * 2.003 * t)
            add(4.75 * block, .085 * body * envelope, (voice - 1.5) * .35)
    for beat in range(40):
        start = beat * 0.5
        t = time(0.32)
        phase = tau * (48 * t + 37 / 36 * (1 - np.exp(-36 * t)))
        add(start, 0.33 * np.sin(phase) * np.exp(-17 * t) * np.minimum(t / .006, 1))
        t = time(0.16)
        noise = rng.normal(0, 1, len(t))
        add(start + .25, .036 * np.diff(noise, prepend=0) * np.exp(-56 * t), .32)
        if beat % 2 == 0:
            root = (38, 38, 34, 41, 36)[beat // 8]
            for i, offset in enumerate((0, 7, 12)):
                t = time(1.38)
                frequency = tone(root + offset)
                envelope = (1 - np.exp(-14 * t)) * np.exp(-2.8 * t)
                partials = np.sin(tau * frequency * t) + .14 * np.sin(2 * tau * frequency * t)
                add(start, .105 * envelope * partials, (i - 1) * .56)
    for i, start in enumerate(CUTS):
        for note, pan in ((74 + (i % 3) * 3, -.56), (81 + (i % 3) * 3, .46)):
            t = time(.75)
            signal = np.sin(tau * tone(note) * t) * (1 - np.exp(-300 * t)) * np.exp(-7.5 * t)
            add(start, .088 * signal, pan)
    fade = np.minimum(1, np.arange(len(mix))[::-1] / (RATE * .65))
    samples = np.int16(np.clip(mix * fade[:, None], -1, 1) * 32767)
    with wave.open(str(output), "wb") as file:
        file.setparams((2, 2, RATE, 0, "NONE", ""))
        file.writeframes(samples.tobytes())
    return output


def window(time, start, end, fade):
    return np.minimum(np.clip((time - start) / fade, 0, 1), np.clip((end - time) / fade, 0, 1))


def band_noise(rng, count, lo, hi):
    frequency = np.fft.rfftfreq(count, 1 / RATE)
    spectrum = np.fft.rfft(rng.normal(0, 1, count))
    response = (frequency / (frequency + lo)) ** 2 / (1 + (frequency / hi) ** 4)
    signal = np.fft.irfft(spectrum * response, count)
    return signal / np.std(signal)


def water_mix(score_path, output):
    with wave.open(str(score_path), "rb") as source:
        if (source.getframerate(), source.getnchannels(), source.getsampwidth()) != (RATE, 2, 2):
            raise ValueError("The source score must be 48 kHz stereo PCM16")
        score = np.frombuffer(source.readframes(source.getnframes()), dtype="<i2").reshape(-1, 2)
    if len(score) != 20 * RATE:
        raise ValueError("Expected 20 seconds of source audio")
    time = np.arange(len(score)) / RATE
    rng = np.random.default_rng(25003)
    mix = score.astype(np.float64) / 32768
    for channel in range(2):
        phase = channel * .85
        waves = band_noise(rng, len(time), 120, 920)
        tide = (.48 + .19 * np.sin(2 * np.pi * .7 * time - phase)
                + .25 * np.sin(2 * np.pi * 1.73 * time + phase))
        pour = band_noise(rng, len(time), 620, 3500)
        flutter = .62 + .38 * np.sin(2 * np.pi * 10.5 * time + phase) ** 2
        jet = window(time, 3.12, 5.43, .28)
        wake = window(time, 12.9, 15.55, .40)
        mix[:, channel] += .016 * waves * tide * window(time, 0, 20, .35)
        mix[:, channel] += (.029 if channel == 0 else .019) * pour * flutter * jet
        mix[:, channel] += .018 * waves * (.70 + .30 * np.sin(2 * np.pi * 3.1 * time) ** 2) * wake
    with wave.open(str(output), "wb") as file:
        file.setparams((2, 2, RATE, 0, "NONE", ""))
        file.writeframes(np.int16(np.clip(mix, -.98, .98) * 32767).tobytes())
    return output


def cue_mix(water_path, path):
    with wave.open(str(water_path), "rb") as source:
        assert (source.getnchannels(), source.getsampwidth(), source.getframerate()) == (2, 2, 48000)
        mixed = np.frombuffer(source.readframes(source.getnframes()), dtype="<i2").reshape(-1, 2).astype(np.float32) / 32768
    assert len(mixed) == 960000
    for label, seconds, pitch, gain in CUES:
        index = round(seconds * 48000)
        t = np.arange(9600) / 48000
        env = (1 - np.exp(-t * 175)) * np.exp(-t * 29)
        wavelet = np.sin(2 * np.pi * pitch * t + 4 * np.exp(-t * 20))
        mixed[index:index + len(t), :] += (gain * env * wavelet)[:, None]
    with wave.open(str(path), "wb") as output:
        output.setparams((2, 2, 48000, 0, "NONE", ""))
        output.writeframes(np.int16(np.clip(mixed, -.995, .995) * 32767).tobytes())
    return path

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    out = parser.parse_args().out
    out.mkdir(parents=True, exist_ok=True)
    score = synthesize(out / "score.wav")
    wet = water_mix(score, out / "water.wav")
    print(cue_mix(wet, out / "mix.wav"))
