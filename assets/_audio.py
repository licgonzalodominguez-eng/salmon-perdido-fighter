# Procesa el audio generado (assets/source/audio/raw/*.mp3) -> assets/audio/*.mp3 listo para el juego.
#   - efectos y voces: recorta silencios, empareja volumen, mono 64 kbps
#   - locutor: corta la toma larga en frases, baja un poco el tono y le agrega eco de estadio
#   - música: volumen parejo, estéreo 96 kbps
# uso: python assets/_audio.py
import os, subprocess, sys, glob
sys.path.insert(0, os.path.dirname(__file__))
HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "source", "audio", "raw")
OUT = os.path.join(HERE, "audio")
os.makedirs(OUT, exist_ok=True)

# frases del locutor, en el orden en que están en la toma larga
ANN = ["round1", "round2", "round3", "round4", "round5", "final", "fight", "ko", "time", "draw",
       "flawless", "finish_him", "finish_her", "fatality", "choose",
       "n_michiloco", "n_lupita", "n_bruce", "n_kai", "n_atlas", "n_nocturna", "n_viper", "n_yubari", "n_ratin",
       "w_michiloco", "w_lupita", "w_bruce", "w_kai", "w_atlas", "w_nocturna", "w_viper", "w_yubari", "w_ratin"]

TRIM = ("silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.01,"
        "areverse,silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03,areverse")
NORM = "loudnorm=I=-14:TP=-1.5:LRA=11"


def ff(args):
    r = subprocess.run(["ffmpeg", "-v", "error", "-y"] + args, capture_output=True, text=True)
    if r.returncode: print(r.stderr); raise SystemExit(1)


def clip(src, dst, extra="", kbps=64, mono=True):
    chain = ",".join(x for x in [TRIM, extra, NORM] if x)
    ff(["-i", src, "-af", chain, "-ar", "44100"] + (["-ac", "1"] if mono else []) +
       ["-c:a", "libmp3lame", "-b:a", f"{kbps}k", dst])


def loop_music(src, dst, xf=1.5, sr=44100):
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "quiet", "-i", src, "-af", TRIM + ",loudnorm=I=-20:TP=-2:LRA=11",
                          "-ac", "2", "-ar", str(sr), "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2)
    d = int(xf * sr)
    ramp = np.linspace(0, 1, d, dtype=np.float32)[:, None]
    # nuevo = T[d : L-d] + (cola que se apaga + cabeza que aparece); al repetir sigue en T[d]
    tail = x[-d:] * np.sqrt(1 - ramp) + x[:d] * np.sqrt(ramp)
    y = np.concatenate([x[d:-d], tail]).astype(np.float32)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", "2", "-i", "-",
                    "-c:a", "libmp3lame", "-b:a", "96k", dst], input=y.tobytes(), check=True)


def main():
    n = 0
    # efectos de sonido (todo lo que no es voz, locutor ni música)
    for p in sorted(glob.glob(os.path.join(RAW, "*.mp3"))):
        name = os.path.splitext(os.path.basename(p))[0]
        if name.startswith(("v_", "vt_", "announcer", "music_")): continue
        clip(p, os.path.join(OUT, "s_" + name + ".mp3")); n += 1
    # voces de personajes (Ratín: un poco más agudo, es un ratón)
    for p in sorted(glob.glob(os.path.join(RAW, "v_*.mp3"))):
        name = os.path.splitext(os.path.basename(p))[0]
        extra = "asetrate=44100*1.12,aresample=44100,atempo=0.95" if "_ratin_" in name else ""
        clip(p, os.path.join(OUT, name + ".mp3"), extra); n += 1
    # locutor: cortar la toma en frases
    from _asplit2 import split
    take = os.path.join(RAW, "announcer_all.mp3")
    segs = split(take, [1.3] * len(ANN))
    if len(segs) != len(ANN): raise SystemExit(f"locutor: {len(segs)} frases, esperaba {len(ANN)}")
    deep = "asetrate=44100*0.9,aresample=44100,atempo=1.08,aecho=0.8:0.6:70|140:0.22|0.12"
    for key, (a, b) in zip(ANN, segs):
        tmp = os.path.join(OUT, "_tmp.wav")
        ff(["-ss", f"{max(0, a - 0.03):.3f}", "-to", f"{b + 0.05:.3f}", "-i", take, tmp])
        clip(tmp, os.path.join(OUT, "a_" + key + ".mp3"), deep); n += 1
        os.remove(tmp)
    # locutor: nombres de los luchadores que se sumaron después (tomas sueltas en source/audio/ann_extra)
    for p in sorted(glob.glob(os.path.join(HERE, "source", "audio", "ann_extra", "*.mp3"))):
        key = os.path.splitext(os.path.basename(p))[0]
        clip(p, os.path.join(OUT, "a_" + key + ".mp3"), deep); n += 1
    # música: loop sin corte (el final se funde con el principio)
    for p in sorted(glob.glob(os.path.join(RAW, "music_*.mp3"))):
        name = os.path.splitext(os.path.basename(p))[0]
        loop_music(p, os.path.join(OUT, name + ".mp3")); n += 1
    tot = sum(os.path.getsize(os.path.join(OUT, f)) for f in os.listdir(OUT))
    print(f"{n} archivos -> assets/audio ({tot // 1024} KB)")


if __name__ == "__main__":
    main()
