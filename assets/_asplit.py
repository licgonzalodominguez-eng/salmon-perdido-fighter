# corta una toma larga en frases usando los silencios; imprime los segmentos
import subprocess, sys, re
src, min_sil = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 0.25
out = subprocess.run(["ffmpeg","-hide_banner","-i",src,"-af",f"silencedetect=noise=-38dB:d={min_sil}","-f","null","-"],capture_output=True,text=True).stderr
dur = float(subprocess.run(["ffprobe","-v","quiet","-show_entries","format=duration","-of","csv=p=0",src],capture_output=True,text=True).stdout)
st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", out)]
en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", out)]
# segmentos de sonido = entre fin de un silencio y el inicio del siguiente
bounds = []
cur = 0.0
for s, e in zip(st, en + [dur]):
    if s - cur > 0.08: bounds.append((cur, s))
    cur = e
if dur - cur > 0.08: bounds.append((cur, dur))
for i, (a, b) in enumerate(bounds): print(f"{i:2d} {a:6.2f} {b:6.2f} {b-a:4.2f}")
