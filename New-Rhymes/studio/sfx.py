"""Jungle and ocean sound effects synthesised from maths only, so there is nothing to licence."""
import numpy as np

SR = 48000


def _env(n, attack=0.01, release=0.3):
    a, r = min(int(attack * SR), n), min(int(release * SR), n)
    e = np.ones(n)
    e[:a] *= np.linspace(0, 1, a)
    e[n - r:] *= np.linspace(1, 0, r)
    return e


def _smooth(x, width):
    return np.convolve(x, np.ones(width) / width, mode="same")


def stream(seconds, rng):
    """Soft running water: band-limited noise with a slow ripple."""
    n = int(seconds * SR)
    noise = rng.standard_normal(n)
    band = _smooth(noise, 6) - _smooth(noise, 60)
    ripple = _smooth(rng.standard_normal(n // 1000 + 2), 5)
    ripple = np.interp(np.arange(n), np.arange(len(ripple)) * 1000, ripple)
    return band * (0.8 + 0.25 * ripple) * 0.05


def chirp(rng):
    notes = []
    base = rng.uniform(2200, 3400)
    for _ in range(rng.integers(2, 5)):
        n = int(rng.uniform(0.06, 0.12) * SR)
        f = np.linspace(base, base * rng.uniform(1.15, 1.5), n)
        notes.append(np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.01, 0.04))
        notes.append(np.zeros(int(0.05 * SR)))
    return np.concatenate(notes) * 0.06


def rustle(rng):
    n = int(rng.uniform(0.5, 0.9) * SR)
    noise = rng.standard_normal(n)
    grain = np.abs(_smooth(rng.standard_normal(n), 300)) * 12
    return (noise - _smooth(noise, 12)) * grain * np.hanning(n) * 0.04


def step(rng):
    n = int(0.22 * SR)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * rng.uniform(75, 100) * t) * np.exp(-t * 22) * _env(n, 0.005, 0.05) * 0.16


def plink(rng):
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    f = rng.uniform(700, 1100) * (1 + 1.2 * t)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14) * 0.07


def bubbles(rng):
    """A short run of rising blips."""
    out = np.zeros(int(0.9 * SR))
    for _ in range(rng.integers(4, 9)):
        n = int(rng.uniform(0.04, 0.09) * SR)
        f = np.linspace(1.0, rng.uniform(1.5, 2.2), n) * rng.uniform(350, 900)
        i = int(rng.uniform(0, 0.8) * SR)
        out[i:i + n] += np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.005, 0.03) * 0.05
    return out


def whoosh(rng):
    n = int(rng.uniform(0.7, 1.1) * SR)
    noise = rng.standard_normal(n)
    return (_smooth(noise, 24) - _smooth(noise, 200)) * np.hanning(n) ** 2 * 0.22


def bell(rng):
    n = int(0.6 * SR)
    t = np.arange(n) / SR
    f = rng.choice([1568, 1760, 2093, 2349])
    return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * 2.76 * f * t)) * np.exp(-t * 9) * _env(n, 0.003, 0.1) * 0.025


def cluck(rng):
    """A few short falling blips, like a hen."""
    notes = []
    for _ in range(rng.integers(2, 4)):
        n = int(rng.uniform(0.05, 0.08) * SR)
        f = np.linspace(rng.uniform(600, 800), rng.uniform(350, 450), n)
        phase = 2 * np.pi * np.cumsum(f) / SR
        notes += [(np.sin(phase) + 0.5 * np.sin(2 * phase)) * _env(n, 0.005, 0.03), np.zeros(int(0.09 * SR))]
    return np.concatenate(notes) * 0.05


def beep(rng):
    """Two soft radio beeps."""
    n = int(0.12 * SR)
    t = np.arange(n) / SR
    tone = np.sin(2 * np.pi * rng.choice([880, 988]) * t) * _env(n, 0.01, 0.04)
    return np.concatenate([tone, np.zeros(int(0.1 * SR)), tone]) * 0.04


def creak(rng):
    """A slow wooden door creak."""
    n = int(0.9 * SR)
    f = np.linspace(rng.uniform(90, 110), rng.uniform(150, 180), n)
    saw = (np.cumsum(f) / SR) % 1 - 0.5
    return (saw - _smooth(saw, 20)) * np.hanning(n) * 0.08


def track(duration, cues, seed=7, kind="jungle"):
    """Stereo (n, 2) bed. cues = [(start_seconds, shot_description)]."""
    rng = np.random.default_rng(seed)
    out = np.zeros((int(duration * SR), 2))

    def put(sound, at, pan):
        i = int(at * SR)
        sound = sound[: max(0, len(out) - i)]
        out[i:i + len(sound), 0] += sound * (1 - pan)
        out[i:i + len(sound), 1] += sound * pan

    water = stream(duration, rng)
    if kind == "snow":  # soft wind
        water = _smooth(water, 90) * 1.2
    if kind == "ocean":
        water = _smooth(water, 40) * 0.8
    if kind in ("farm", "space"):  # no water bed
        water = water * 0
    out[:, 0] += water
    out[:, 1] += np.roll(water, SR // 3)
    for at, desc in cues:
        d = desc.lower()
        if kind == "space":
            put(bell(rng), at + 0.5, rng.uniform(0.2, 0.8))
            put(bell(rng), at + 2.2, rng.uniform(0.2, 0.8))
            if any(w in d for w in ("moon base", "establishing")):
                put(beep(rng), at + 1.0, rng.uniform(0.3, 0.7))
            if any(w in d for w in ("leaping", "trail", "planets")):
                put(whoosh(rng), at + 0.8, rng.uniform(0.3, 0.7))
            if any(w in d for w in ("walking", "sniffing", "trotting")):
                for k in range(5):
                    put(step(rng) * 0.6, at + 0.8 + k * 60 / 96, 0.5)
            continue
        if kind == "farm":
            put(rustle(rng), at + 0.2, rng.uniform(0.3, 0.7))
            if any(w in d for w in ("establishing", "wide view", "garden", "sunrise")):
                put(chirp(rng), at + 1.0, rng.uniform(0.2, 0.8))
                put(chirp(rng), at + 2.7, rng.uniform(0.2, 0.8))
            if "barn" in d and "asleep" in d:
                put(creak(rng), at + 0.5, 0.5)
            if any(w in d for w in ("rooster", "duckling")):
                put(cluck(rng), at + 1.8, rng.uniform(0.3, 0.7))
            if any(w in d for w in ("walking", "trotting", "springing", "strutting")):
                for k in range(6):
                    put(step(rng), at + 0.8 + k * 60 / 104, 0.5)
            continue
        if kind == "snow":
            put(rustle(rng), at + 0.3, rng.uniform(0.3, 0.7))
            for k in range(3):
                put(bell(rng), at + 0.6 + k * 1.2, rng.uniform(0.2, 0.8))
            if any(w in d for w in ("walking", "trotting", "waddle", "running", "leading", "dancing")):
                for k in range(6):
                    put(step(rng), at + 0.8 + k * 60 / 112, 0.5)
            continue
        if kind == "ocean":
            put(bubbles(rng), at + 0.4, rng.uniform(0.3, 0.7))
            if any(w in d for w in ("swim", "leap", "curving", "racing", "dancing", "party")):
                put(whoosh(rng), at + 1.6, rng.uniform(0.3, 0.7))
            if any(w in d for w in ("bubble", "tapping", "pop")):
                put(bubbles(rng), at + 2.4, rng.uniform(0.3, 0.7))
            continue
        put(rustle(rng), at + 0.2, rng.uniform(0.3, 0.7))
        if any(w in d for w in ("toucan", "parrot", "establishing", "wide view")):
            put(chirp(rng), at + 1.0, rng.uniform(0.2, 0.8))
            put(chirp(rng), at + 2.7, rng.uniform(0.2, 0.8))
        if any(w in d for w in ("walking", "tapping", "padding", "parade", "trotting", "hopping", "leap")):
            for k in range(6):
                put(step(rng), at + 1.0 + k * 60 / 108, 0.5)
        if "stream" in d:
            put(plink(rng), at + 1.6, rng.uniform(0.3, 0.7))
            put(plink(rng), at + 2.4, rng.uniform(0.3, 0.7))
    fade = _env(len(out), 1.0, 3.0)
    return out * fade[:, None]
