"""Tiny pure-python synth: music beds and sound effects -> stereo WAV."""
import math
import random
import struct
import wave
from array import array

SR = 44100
TAU = 2 * math.pi


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


class Track:
    def __init__(self, dur):
        self.dur = dur
        self.n = int(dur * SR)
        self.l = array('f', [0.0]) * self.n
        self.r = array('f', [0.0]) * self.n
        self.rnd = random.Random(7)

    def add(self, t, samples, gain=1.0, pan=0.0):
        i0 = int(t * SR)
        gl = gain * math.cos((pan + 1) * math.pi / 4)
        gr = gain * math.sin((pan + 1) * math.pi / 4)
        l, r, n = self.l, self.r, self.n
        for k, v in enumerate(samples):
            i = i0 + k
            if i >= n:
                break
            if i >= 0:
                l[i] += v * gl
                r[i] += v * gr

    # ---- voices -------------------------------------------------------
    def tone(self, t, m, d, g=.3, harm=((1, 1.0),), atk=.01, dec=3.0, pan=0.0, vib=0.0, rel=.05, sus=False):
        f = hz(m) if m < 200 else m
        n = int(d * SR)
        w = TAU * f / SR
        out = []
        for i in range(n):
            tt = i / SR
            e = min(1.0, tt / atk) * (1.0 if sus else math.exp(-dec * tt))
            if tt > d - rel:
                e *= max(0.0, (d - tt) / rel)
            ph = w * i + (vib * math.sin(TAU * 5 * tt) if vib else 0)
            out.append(e * sum(a * math.sin(ph * h) for h, a in harm))
        self.add(t, out, g, pan)

    def pluck(self, t, m, d=1.2, g=.3, pan=0.0):
        self.tone(t, m, d, g, ((1, 1), (2, .45), (3, .2), (4, .08)), atk=.004, dec=4.5, pan=pan)

    def bell(self, t, m, d=2.0, g=.25, pan=0.0):
        f = hz(m)
        n = int(d * SR)
        out = []
        parts = [(1, 1.0, 2.2), (2.76, .5, 3.5), (5.4, .3, 5.0), (8.93, .15, 7.0)]
        for i in range(n):
            tt = i / SR
            out.append(sum(a * math.exp(-dd * tt) * math.sin(TAU * f * p * tt) for p, a, dd in parts))
        self.add(t, out, g, pan)

    def pad(self, t, ms, d, g=.12, pan=0.0, atk=1.2, rel=1.2):
        n = int(d * SR)
        out = [0.0] * n
        for m in ms:
            for det in (-.07, 0.0, .07):
                f = hz(m + det)
                w = TAU * f / SR
                for i in range(n):
                    tt = i / SR
                    e = min(1.0, tt / atk) * min(1.0, max(0.0, (d - tt) / rel))
                    out[i] += e * (math.sin(w * i) + .3 * math.sin(2 * w * i) + .12 * math.sin(3 * w * i))
        self.add(t, out, g / (len(ms) * 1.5), pan)

    def bass(self, t, m, d=.4, g=.4):
        self.tone(t, m, d, g, ((1, 1), (2, .35), (3, .1)), atk=.006, dec=3.0)

    def kick(self, t, g=.9):
        n = int(.35 * SR)
        ph, out = 0.0, []
        for i in range(n):
            tt = i / SR
            ph += TAU * (46 + 130 * math.exp(-tt * 28)) / SR
            out.append(math.sin(ph) * math.exp(-tt * 9) * (1 + .5 * math.exp(-tt * 80)))
        self.add(t, out, g)

    def snare(self, t, g=.5):
        n = int(.22 * SR)
        out = [(self.rnd.uniform(-1, 1) * .8 + math.sin(TAU * 190 * i / SR) * .5) * math.exp(-i / SR * 20) for i in range(n)]
        self.add(t, out, g)

    def hat(self, t, g=.2, open_=False, pan=0.0):
        n = int((.18 if open_ else .05) * SR)
        prev, out = 0.0, []
        for i in range(n):
            x = self.rnd.uniform(-1, 1)
            out.append((x - prev) * math.exp(-i / SR * (18 if open_ else 70)))
            prev = x
        self.add(t, out, g, pan)

    def clap(self, t, g=.4):
        for k in range(3):
            n = int(.07 * SR)
            out = [self.rnd.uniform(-1, 1) * math.exp(-i / SR * 45) for i in range(n)]
            self.add(t + k * .011, out, g * .6)
        n = int(.18 * SR)
        self.add(t + .033, [self.rnd.uniform(-1, 1) * math.exp(-i / SR * 22) for i in range(n)], g)

    # ---- sfx ----------------------------------------------------------
    def whoosh(self, t, d=.9, g=.35, up=True, pan=0.0):
        n = int(d * SR)
        lp, out = 0.0, []
        for i in range(n):
            u = i / n
            env = math.sin(math.pi * u) ** 1.5
            c = .02 + .5 * (u if up else 1 - u) ** 2
            lp += c * (self.rnd.uniform(-1, 1) - lp)
            out.append(lp * env * 3.0)
        self.add(t, out, g, pan)

    def riser(self, t, d=2.0, g=.3):
        n = int(d * SR)
        ph, lp, out = 0.0, 0.0, []
        for i in range(n):
            u = i / n
            ph += TAU * (180 + 1600 * u * u) / SR
            lp += (.03 + .5 * u * u) * (self.rnd.uniform(-1, 1) - lp)
            out.append((math.sin(ph) * .5 + lp * 2.0) * u ** 1.3)
        self.add(t, out, g)

    def impact(self, t, g=.9):
        n = int(1.6 * SR)
        ph, lp, out = 0.0, 0.0, []
        for i in range(n):
            tt = i / SR
            ph += TAU * (38 + 60 * math.exp(-tt * 14)) / SR
            lp += .25 * (self.rnd.uniform(-1, 1) - lp)
            out.append(math.sin(ph) * math.exp(-tt * 2.6) + lp * math.exp(-tt * 9) * .8)
        self.add(t, out, g)

    def pop(self, t, g=.4, base=420, pan=0.0):
        n = int(.14 * SR)
        ph, out = 0.0, []
        for i in range(n):
            tt = i / SR
            ph += TAU * (base + base * 1.6 * (1 - math.exp(-tt * 40))) / SR
            out.append(math.sin(ph) * math.exp(-tt * 28))
        self.add(t, out, g, pan)

    def tick(self, t, g=.3):
        n = int(.03 * SR)
        self.add(t, [math.sin(TAU * 1800 * i / SR) * math.exp(-i / SR * 150) for i in range(n)], g)

    def chime(self, t, g=.3):
        for k, m in enumerate((76, 80, 83, 88)):
            self.bell(t + k * .09, m, 2.2, g * (1 - k * .1), pan=-.3 + k * .2)

    def zap(self, t, g=.3, down=True):
        n = int(.35 * SR)
        ph, out = 0.0, []
        for i in range(n):
            u = i / n
            f = 2400 * (1 - u) ** 2 + 120 if down else 150 + 2400 * u * u
            ph += TAU * f / SR
            out.append((1 if math.sin(ph) > 0 else -1) * .5 * (1 - u))
        self.add(t, out, g)

    def noise_burst(self, t, d=.25, g=.4):
        n = int(d * SR)
        self.add(t, [self.rnd.uniform(-1, 1) * math.exp(-i / SR * 9) for i in range(n)], g)

    def glitch(self, t, d=.3, g=.3):
        n = int(d * SR)
        out, hold, v = [], 0, 0.0
        for i in range(n):
            if hold <= 0:
                hold = self.rnd.randint(8, 90)
                v = self.rnd.uniform(-1, 1)
            hold -= 1
            out.append(v * (1 - i / n))
        self.add(t, out, g)

    def sweep_down(self, t, d=1.2, g=.35):
        n = int(d * SR)
        ph, out = 0.0, []
        for i in range(n):
            u = i / n
            ph += TAU * (900 * (1 - u) ** 2 + 60) / SR
            out.append(math.sin(ph) * (1 - u) ** .5)
        self.add(t, out, g)

    # ---- chiptune / game ------------------------------------------------
    def square(self, t, m, d, g=.2, duty=.5, dec=2.0, pan=0.0, slide=0.0):
        f = hz(m) if m < 200 else m
        n = int(d * SR)
        ph, out = 0.0, []
        for i in range(n):
            tt = i / SR
            ph += f * (1 + slide * tt) / SR
            e = math.exp(-dec * tt) * min(1.0, tt / .002) * min(1.0, max(0.0, (d - tt) / .01))
            out.append((1.0 if (ph % 1.0) < duty else -1.0) * e)
        self.add(t, out, g, pan)

    def tri(self, t, m, d, g=.3, dec=1.5, pan=0.0):
        f = hz(m) if m < 200 else m
        n = int(d * SR)
        out = []
        for i in range(n):
            tt = i / SR
            ph = (f * tt) % 1.0
            v = 4 * abs(ph - .5) - 1
            out.append(v * math.exp(-dec * tt) * min(1.0, tt / .003) * min(1.0, max(0.0, (d - tt) / .01)))
        self.add(t, out, g, pan)

    def coin(self, t, g=.3):
        self.square(t, 83, .07, g, .5, 1.0)
        self.square(t + .07, 88, .35, g, .5, 5.0)

    def jump(self, t, g=.25):
        self.square(t, 300, .22, g, .25, 4.0, slide=5.0)

    def powerup(self, t, g=.22):
        for k, m in enumerate((72, 76, 79, 84, 88, 91)):
            self.square(t + k * .06, m, .09, g, .25, 3.0)

    def explode(self, t, g=.5, d=.7):
        n = int(d * SR)
        lp, out = 0.0, []
        for i in range(n):
            u = i / n
            lp += (.35 * (1 - u) + .02) * (self.rnd.uniform(-1, 1) - lp)
            out.append(lp * (1 - u) ** 1.5 * 3)
        self.add(t, out, g)

    def laser(self, t, g=.2):
        self.square(t, 1400, .2, g, .5, 6.0, slide=-4.0)

    def sample(self, t, path, g=.6, pan=0.0):
        import wave as _w
        w = _w.open(str(path))
        raw = w.readframes(w.getnframes())
        sr = w.getframerate()
        vals = struct.unpack('<%dh' % (len(raw) // 2), raw)
        ratio = sr / SR
        n = int(len(vals) / ratio)
        out = [vals[min(len(vals) - 1, int(i * ratio))] / 32768.0 for i in range(n)]
        self.add(t, out, g, pan)

    def chip_arp(self, t0, t1, notes, step, g=.12, duty=.25, pan=0.0):
        t, i = t0, 0
        while t < t1 - .02:
            self.square(t, notes[i % len(notes)], step * .9, g, duty, 5.0, pan=pan * (-1) ** i)
            t += step
            i += 1

    def chip_beat(self, bpm, start, end, g=1.0):
        step = 60.0 / bpm
        t, i = start, 0
        while t < end - .05:
            if i % 4 in (0, 2):
                self.kick(t, .7 * g)
            if i % 4 in (1, 3):
                self.noise_burst(t, .12, .25 * g)
            self.hat(t + step / 2, .1 * g)
            t += step
            i += 1

    # ---- patterns -----------------------------------------------------
    def beat(self, bpm, start, end, kick=True, snare=True, hats=True, g=1.0):
        step = 60.0 / bpm
        t, i = start, 0
        while t < end - .05:
            beat_i = i % 4
            if kick and beat_i in (0, 2) or (kick and beat_i == 3 and i % 8 == 7):
                self.kick(t, .8 * g)
            if snare and beat_i in (1, 3):
                self.snare(t, .35 * g)
            if hats:
                self.hat(t + step / 2, .12 * g, pan=.3)
            t += step
            i += 1

    def four_floor(self, bpm, start, end, g=1.0):
        step = 60.0 / bpm
        t = start
        while t < end - .05:
            self.kick(t, .85 * g)
            self.hat(t + step / 2, .16 * g, True, pan=-.3)
            t += step

    # ---- master -------------------------------------------------------
    def master(self, path, reverb=.25, fade_out=.9, peak=.9):
        n = self.n
        for ch in (self.l, self.r):
            delays = (1557, 1617, 1491, 1422) if ch is self.l else (1640, 1703, 1531, 1459)
            wet = array('f', [0.0]) * n
            for d in delays:
                buf = array('f', ch)
                for i in range(d, n):
                    buf[i] += .62 * buf[i - d]
                for i in range(n):
                    wet[i] += buf[i] - ch[i]
            # one slower echo
            e = int(.33 * SR) if ch is self.l else int(.37 * SR)
            for i in range(e, n):
                wet[i] += .22 * ch[i - e]
            for i in range(n):
                ch[i] += wet[i] * reverb * .25
        mx = max(max(map(abs, self.l)), max(map(abs, self.r)), 1e-6)
        k = peak / mx
        fo = int(fade_out * SR)
        fi = int(.02 * SR)
        frames = array('h')
        for i in range(n):
            e = min(1.0, i / fi) * (min(1.0, (n - i) / fo) if i > n - fo else 1.0)
            frames.append(int(math.tanh(self.l[i] * k * 1.1) * 32000 * e))
            frames.append(int(math.tanh(self.r[i] * k * 1.1) * 32000 * e))
        with wave.open(str(path), 'wb') as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(frames.tobytes())
