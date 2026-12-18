"""Junta a voz dos 16 blocos (blocos/blocoNN.mp3, Voice Studio) num voz.wav unico + voz_palavras.json (com "b" = bloco).
Por bloco: transcreve (faster-whisper, modelo local em WHISPER_DIR), alinha as palavras ao texto exato do bloco (difflib),
aperta as pausas > 0,25 s (motor/apertar_pausas.py) e junta com 0,25 s de pausa entre blocos; -14 LUFS no fim.
Uso: WHISPER_DIR=<pasta do modelo small ct2> python3 voz_prep.py"""
import json, os, re, shutil, subprocess, sys, unicodedata, wave, difflib
import numpy as np
from faster_whisper import WhisperModel

AQUI = os.path.dirname(os.path.abspath(__file__)); TMP = os.path.join(AQUI, "_voz_tmp"); os.makedirs(TMP, exist_ok=True)
APERTA = os.path.join(AQUI, "..", "..", "motor", "apertar_pausas.py"); PAUSA = .25


def norm(w):
    w = unicodedata.normalize("NFD", w.lower()); w = "".join(c for c in w if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", w)


def dur(f): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).decode())


modelo = WhisperModel(os.environ["WHISPER_DIR"], device="cpu", compute_type="int8")
todas, partes, t0 = [], [], 0.0
for b in [int(x) for x in os.environ.get("BLOCOS", " ".join(map(str, range(1, 17)))).split()]:
    mp3 = os.path.join(AQUI, "blocos", f"bloco{b:02d}.mp3"); ref = open(os.path.join(AQUI, "blocos", f"bloco{b:02d}.txt"), encoding="utf-8").read().split()
    w16 = os.path.join(TMP, f"b{b:02d}_16k.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-ar", "16000", "-ac", "1", w16], check=True)
    w = wave.open(w16); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    seg, _ = modelo.transcribe(a, language="pt", word_timestamps=True)
    hyp = []
    for s in seg:
        for x in s.words:
            t = x.word.strip()
            if hyp and t.startswith("-"): hyp[-1]["end"] = float(x.end); hyp[-1]["w"] += t
            elif t: hyp.append({"w": t, "start": float(x.start), "end": float(x.end)})
    # alinha: cada palavra do roteiro recebe o tempo da palavra ouvida correspondente; as sem par sao interpoladas
    sm = difflib.SequenceMatcher(a=[norm(x) for x in ref], b=[norm(x["w"]) for x in hyp], autojunk=False)
    tempos = [None] * len(ref)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal" or (op == "replace" and i2 - i1 == j2 - j1):
            for k in range(i2 - i1): tempos[i1 + k] = (hyp[j1 + k]["start"], hyp[j1 + k]["end"])
        elif op == "replace" and j2 > j1:   # n palavras do roteiro dentro do trecho ouvido j1..j2
            a0, a1 = hyp[j1]["start"], hyp[j2 - 1]["end"]; n = i2 - i1
            for k in range(n): tempos[i1 + k] = (a0 + (a1 - a0) * k / n, a0 + (a1 - a0) * (k + 1) / n)
    sem = sum(1 for x in tempos if x is None)
    for i in range(len(tempos)):
        if tempos[i] is None:
            ant = next((tempos[j][1] for j in range(i - 1, -1, -1) if tempos[j]), 0.0)
            pos = next((tempos[j][0] for j in range(i + 1, len(tempos)) if tempos[j]), dur(mp3))
            tempos[i] = (ant, ant + max(.05, (pos - ant) * .5))
    pal = [{"w": r, "start": round(s, 3), "end": round(e, 3)} for r, (s, e) in zip(ref, tempos)]
    for i, p in enumerate(pal):   # folga no fim da palavra (o whisper marca o fim cedo): o corte de pausa nao come a ultima silaba
        lim = pal[i + 1]["start"] if i + 1 < len(pal) else dur(mp3)
        p["end"] = round(min(lim, p["end"] + .1), 3)
    # aperta as pausas do bloco
    bm, bj = os.path.join(TMP, f"b{b:02d}.mp3"), os.path.join(TMP, f"b{b:02d}_palavras.json")
    for f in (bm, bj, bm.replace(".mp3", "_original.mp3"), bj.replace(".json", "_original.json")):
        if os.path.exists(f): os.remove(f)
    shutil.copy(mp3, bm); json.dump(pal, open(bj, "w", encoding="utf-8"), ensure_ascii=False)
    subprocess.run([sys.executable, APERTA, bm, bj, str(PAUSA)], check=True, stdout=subprocess.DEVNULL)
    pal = json.load(open(bj, encoding="utf-8")); d = dur(bm)
    for p in pal: todas.append({"w": p["w"], "start": round(p["start"] + t0, 3), "end": round(p["end"] + t0, 3), "b": b})
    partes.append(bm); t0 += d + PAUSA
    print(f"bloco {b:02d}: {d:.1f}s, {len(ref)} palavras, {len(hyp)} ouvidas, {sem} interpoladas", flush=True)

# junta com 0,25 s de silencio entre blocos e normaliza
lista = os.path.join(TMP, "lista.txt"); sil = os.path.join(TMP, "sil.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"anullsrc=r=44100:cl=mono", "-t", str(PAUSA), sil], check=True)
with open(lista, "w") as f:
    for k, p in enumerate(partes):
        wv = p.replace(".mp3", ".wav"); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", p, "-ar", "44100", "-ac", "1", wv], check=True)
        f.write(f"file '{wv}'\n")
        if k < len(partes) - 1: f.write(f"file '{sil}'\n")
bruto = os.path.join(TMP, "voz_bruta.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lista, "-c", "copy", bruto], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", bruto, "-af", "loudnorm=I=-14:TP=-1:LRA=11", "-ar", "48000", "-ac", "1", os.path.join(AQUI, "voz.wav")], check=True)
json.dump(todas, open(os.path.join(AQUI, "voz_palavras.json"), "w", encoding="utf-8"), ensure_ascii=False)
print(f"voz.wav {dur(os.path.join(AQUI, 'voz.wav')) / 60:.2f} min, {len(todas)} palavras, {len(todas) / dur(os.path.join(AQUI, 'voz.wav')):.2f} pal/s")
