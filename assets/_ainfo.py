# info de audio: duración, volumen y tono medio (F0) de cada archivo
import subprocess, sys, numpy as np
def load(p, sr=16000):
    raw = subprocess.run(["ffmpeg","-v","quiet","-i",p,"-ac","1","-ar",str(sr),"-f","s16le","-"],capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32)/32768, sr
for p in sys.argv[1:]:
    x, sr = load(p)
    f0s=[]; n=640
    for i in range(0, len(x)-n, n//2):
        fr = x[i:i+n]
        if np.sqrt((fr**2).mean()) < 0.03: continue
        fr = fr - fr.mean(); ac = np.correlate(fr, fr, "full")[n-1:]
        lo, hi = sr//400, sr//60
        k = lo + np.argmax(ac[lo:hi])
        if ac[k] > 0.3*ac[0]: f0s.append(sr/k)
    voiced = np.abs(x) > 0.02
    idx = np.where(voiced)[0]
    span = (idx[-1]-idx[0])/sr if len(idx) else 0
    print(f"{p:28s} dur={len(x)/sr:4.1f}s activo={span:4.1f}s pico={np.abs(x).max():.2f} F0={np.median(f0s) if f0s else 0:5.0f}Hz")
