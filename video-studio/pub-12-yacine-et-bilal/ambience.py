import sys, json, numpy as np, wave
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; S = sys.argv[1]; tl = json.load(open(f"{S}/timeline.json")); T = tl["total"]; N = int(T * SR)
rng = np.random.default_rng(4); t = np.arange(N) / SR
sc = tl["scenes"]; INTERIOR = {5, 8}; END = sc[-1]["audioStart"] + sc[-1]["audioDur"] + .6
def bp(x, lo, hi): return sosfilt(butter(2, [lo, hi], 'bandpass', fs=SR, output='sos'), x)
def lp(x, f): return sosfilt(butter(2, f, 'lowpass', fs=SR, output='sos'), x)
# gain extérieur / intérieur (fondus de 0,4 s aux coupes)
ext = np.zeros(N)
for s in sc:
    if s["index"] in INTERIOR: continue
    a, b = int(s["start"] * SR), int(min(s["end"], END) * SR); ext[a:b] = 1
k = int(.4 * SR); ext = np.convolve(ext, np.ones(k) / k, 'same'); intr = np.clip(1 - ext, 0, 1) * (t < END)
# brouhaha d'enfants : bouffées de bruit filtré façon syllabes, très lointaines
murmur = np.zeros(N)
for _ in range(int(T * 9)):
    st = rng.uniform(0, T); d = rng.uniform(.08, .35); n = int(d * SR); i0 = int(st * SR)
    if i0 + n >= N: continue
    f = rng.uniform(500, 1600); burst = bp(rng.standard_normal(n), f * .7, f * 1.4) * np.hanning(n) * rng.uniform(.3, 1)
    murmur[i0:i0 + n] += burst
murmur = lp(murmur, 2600) * .5 + bp(rng.standard_normal(N), 250, 900) * .06
# quelques cris joyeux lointains (glissandos)
for _ in range(int(T / 6)):
    st = rng.uniform(1, T - 2); d = rng.uniform(.25, .5); n = int(d * SR); tt = np.arange(n) / SR; i0 = int(st * SR)
    f0 = rng.uniform(380, 520) * (1 + .35 * np.sin(np.pi * tt / d)); ph = 2 * np.pi * np.cumsum(f0) / SR
    v = (np.sin(ph) + .4 * np.sin(2 * ph) + .2 * np.sin(3 * ph)) * np.hanning(n) * .12; murmur[i0:i0 + n] += lp(v, 2500)
# oiseaux
birds = np.zeros(N)
for _ in range(int(T * 1.6)):
    st = rng.uniform(0, T); i0 = int(st * SR); base = rng.uniform(2600, 4600)
    for r in range(rng.integers(2, 6)):
        d = rng.uniform(.04, .11); n = int(d * SR); tt = np.arange(n) / SR; j = i0 + int(r * rng.uniform(.09, .16) * SR)
        if j + n >= N: break
        f = base * (1 + rng.uniform(-.25, .35) * tt / d); birds[j:j + n] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.hanning(n) * rng.uniform(.1, .25)
wind = lp(rng.standard_normal(N), 400) * .08 * (1 + .5 * np.sin(2 * np.pi * t / 7))
outside = murmur * .55 + birds * .5 + wind
# intérieur : souffle de pièce + oiseau lointain par la fenêtre
inside = lp(rng.standard_normal(N), 300) * .05 + lp(birds, 3000) * .12
amb = outside * ext + inside * intr
# souffles de transition
for s in sc[1:]:
    c = s["start"]; n = int(.7 * SR); i0 = int((c - .45) * SR); tt = np.linspace(0, 1, n)
    w = bp(rng.standard_normal(n), 400, 5000) * np.sin(np.pi * tt) ** 2 * .25; amb[i0:i0 + n] += w
# écran final : carillon doux
for k, (f, dt) in enumerate([(880, 0), (1174.7, .18), (1318.5, .36), (1760, .6)]):
    i0 = int((END + .2 + dt) * SR); n = int(2.5 * SR); tt = np.arange(n) / SR
    if i0 + n < N: amb[i0:i0 + n] += (np.sin(2 * np.pi * f * tt) + .3 * np.sin(2 * np.pi * f * 2.01 * tt)) * np.exp(-tt * 2.2) * .12
st = np.stack([amb * .95 + np.roll(amb, 240) * .05, amb * .95 + np.roll(amb, -240) * .05], 1); st /= np.abs(st).max() / .5
fade = np.ones(N); fade[:int(.6 * SR)] = np.linspace(0, 1, int(.6 * SR)); fade[-int(1.5 * SR):] = np.linspace(1, 0, int(1.5 * SR)); st *= fade[:, None]
with wave.open(f"{S}/ambience.wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())
print("ok", T, "end card at", round(END, 2))
