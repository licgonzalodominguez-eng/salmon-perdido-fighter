# Corta una toma en N frases eligiendo los N-1 silencios que mejor encajan con la duración esperada
# de cada frase (programación dinámica). uso: _asplit2.py toma.mp3 dur1 dur2 ... -> imprime cortes
import subprocess, sys, re, math
def silences(src, d=0.12, noise=-36):
    out = subprocess.run(["ffmpeg","-hide_banner","-i",src,"-af",f"silencedetect=noise={noise}dB:d={d}","-f","null","-"],capture_output=True,text=True).stderr
    st = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", out)]
    en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", out)]
    return list(zip(st, en))
def duration(src):
    return float(subprocess.run(["ffprobe","-v","quiet","-show_entries","format=duration","-of","csv=p=0",src],capture_output=True,text=True).stdout)
def split(src, exp):
    dur = duration(src); sil = silences(src)
    # sonido real: desde el fin del primer silencio inicial hasta el inicio del silencio final
    t0 = sil[0][1] if sil and sil[0][0] <= 0.02 else 0.0
    t1 = sil[-1][0] if sil and sil[-1][1] >= dur - 0.05 else dur
    cand = [(s, e) for s, e in sil if s > t0 + 0.1 and e < t1 - 0.1]
    N = len(exp); tot = sum(exp); scale = (t1 - t0 - sum(0 for _ in cand)) / tot
    E = [x * scale for x in exp]
    INF = float("inf")
    # dp[k][j] = mejor puntaje usando k cortes, el último en cand[j]
    def cost(a, b, k):                         # segmento k va de a a b
        d = max(0.05, b - a); return 2.0 * abs(math.log(d / E[k]))
    M = len(cand)
    dp = [[-INF] * M for _ in range(N)]; bk = [[-1] * M for _ in range(N)]
    for j, (s, e) in enumerate(cand):
        dp[1][j] = math.log(e - s) - cost(t0, s, 0)
    for k in range(2, N):
        for j in range(M):
            for i in range(j):
                v = dp[k-1][i] + math.log(cand[j][1]-cand[j][0]) - cost(cand[i][1], cand[j][0], k-1)
                if v > dp[k][j]: dp[k][j], bk[k][j] = v, i
    best, bj = -INF, -1
    for j in range(M):
        v = dp[N-1][j] - cost(cand[j][1], t1, N-1)
        if v > best: best, bj = v, j
    cuts = []; k = N - 1; j = bj
    while k >= 1: cuts.append(j); j = bk[k][j]; k -= 1
    cuts = cuts[::-1]
    segs = []; a = t0
    for j in cuts: segs.append((a, cand[j][0])); a = cand[j][1]
    segs.append((a, t1))
    return segs
if __name__ == "__main__":
    src = sys.argv[1]; exp = [float(x) for x in sys.argv[2:]]
    for i, (a, b) in enumerate(split(src, exp)): print(f"{i} {a:6.2f} {b:6.2f} {b-a:4.2f} (esp {exp[i]:.2f})")
