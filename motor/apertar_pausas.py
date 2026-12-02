"""V4 (29/11/2026) - aperta as pausas da voz antes do build: os 5 videos do canal tem ZERO pausa > 0,25 s.
Corta cada silencio entre palavras maior que MAX (padrao 0,16 s) para MAX e desloca os tempos das palavras.
Uso: python3 apertar_pausas.py voz.mp3 voz_palavras.json [max_s]
Gera voz_original.mp3 / voz_palavras_original.json (backup, nunca sobrescreve) e regrava voz.mp3 + voz_palavras.json.
Depois rode o build.py normalmente (ele le voz_palavras.json)."""
import sys, json, os, shutil, subprocess

voz, pal_arq = sys.argv[1], sys.argv[2]; MAX = float(sys.argv[3]) if len(sys.argv) > 3 else .16
pal = json.load(open(pal_arq, encoding="utf-8"))
base, ext = os.path.splitext(voz)
for a, b in ((voz, f"{base}_original{ext}"), (pal_arq, pal_arq.replace(".json", "_original.json"))):
    if not os.path.exists(b): shutil.copy(a, b)
voz_src = f"{base}_original{ext}"; pal = json.load(open(pal_arq.replace(".json", "_original.json"), encoding="utf-8"))
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", voz_src]).decode())
# trechos mantidos: [ini, fim] do audio original
cortes = []  # (ini, fim) de silencio removido
prev_end = 0.0
lead = pal[0]["start"] if pal else 0
if lead > .08: cortes.append((0.0, lead - .05))          # comeca falando (gancho no quadro 1)
for i in range(1, len(pal)):
    gap = pal[i]["start"] - pal[i - 1]["end"]
    if gap > MAX:
        meio = pal[i - 1]["end"] + MAX / 2
        cortes.append((meio, meio + gap - MAX))
keep, cur = [], 0.0
for a, b in cortes:
    if a > cur: keep.append((cur, a))
    cur = b
keep.append((cur, dur))
def novo_t(t):
    rem = sum(min(b, t) - a for a, b in cortes if t > a)
    return round(t - rem, 3)
out = [dict(p, start=novo_t(p["start"]), end=novo_t(p["end"])) for p in pal]
filt = "".join(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={max(0, b - a - .008):.3f}:d=0.008[k{i}];" for i, (a, b) in enumerate(keep))
filt += "".join(f"[k{i}]" for i in range(len(keep))) + f"concat=n={len(keep)}:v=0:a=1[a]"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", voz_src, "-filter_complex", filt, "-map", "[a]", "-b:a", "192k", voz], check=True)
json.dump(out, open(pal_arq, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
novo = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", voz]).decode())
print(f"pausas cortadas: {len(cortes)} | {dur:.2f} s -> {novo:.2f} s")
