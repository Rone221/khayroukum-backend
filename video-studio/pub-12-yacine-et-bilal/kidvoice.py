import json, sys, wave, numpy as np, pyworld as pw, soundfile as sf
from piper import PiperVoice, SynthesisConfig
S = sys.argv[1]; only = sys.argv[2:] 
lines = json.load(open(f"{S}/lines.json"))
M = "/home/user/MoneyPrinterTurbo/models/piper/"
VOICES = {  # base, speaker, length, f0 factor, formant factor
  "Y": (PiperVoice.load(M + "fr_FR-siwis-medium.onnx"), None, 0.98, 1.42, 1.13, 0.75),
  "B": (PiperVoice.load(M + "fr_FR-upmc-medium.onnx"), 0, 1.05, 1.30, 1.11, 0.6),
}
def kid(x, sr, f0k, fk):
    x = x.astype(np.float64); f0, t = pw.harvest(x, sr, f0_floor=70, f0_ceil=600, frame_period=5)
    sp = pw.cheaptrick(x, f0, t, sr); ap = pw.d4c(x, f0, t, sr)
    n = sp.shape[1]; idx = np.clip(np.arange(n) / fk, 0, n - 1)   # étire l'enveloppe vers le haut (formants plus aigus)
    lo = np.floor(idx).astype(int); hi = np.minimum(lo + 1, n - 1); w = idx - lo
    sp2 = sp[:, lo] * (1 - w) + sp[:, hi] * w
    y = pw.synthesize(np.ascontiguousarray(f0 * f0k), np.ascontiguousarray(sp2), np.ascontiguousarray(ap), sr, frame_period=5)
    return y / (np.abs(y).max() + 1e-9) * 0.9
for i, (who, _, tts) in enumerate(lines, 1):
    if only and str(i) not in only: continue
    v, spk, ls, f0k, fk, ns = VOICES[who]
    cfg = SynthesisConfig(speaker_id=spk, length_scale=ls, noise_scale=ns, noise_w_scale=0.8)
    chunks = list(v.synthesize(tts, syn_config=cfg)); sr = chunks[0].sample_rate
    parts = []
    for k, c in enumerate(chunks):
        parts.append(c.audio_int16_array.astype(np.float64) / 32768)
        if k < len(chunks) - 1: parts.append(np.zeros(int(sr * .28)))
    y = kid(np.concatenate(parts), sr, f0k, fk)
    sf.write(f"{S}/raw/l{i}.wav", y, sr)
    print(i, who, round(len(y) / sr, 2))
