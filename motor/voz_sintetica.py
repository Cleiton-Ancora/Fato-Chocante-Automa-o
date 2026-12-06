#!/usr/bin/env python3
"""Voz sintetica para TESTE de motor (04/12/2026): nao gasta credito do ElevenLabs.
Gera voz.wav (espeak-ng pt-br) + palavras.json com o tempo de cada palavra (estimado por letras dentro de cada frase,
que e gerada separada, entao o erro fica preso a frase).

Uso: python3 motor/voz_sintetica.py roteiro.txt pasta_saida [velocidade]
roteiro.txt: uma frase por linha. Precisa de: apt-get install -y espeak-ng
"""
import json, os, subprocess, sys

def main(rot, pasta, vel=165):
    os.makedirs(pasta, exist_ok=True); frases = [l.strip() for l in open(rot, encoding="utf-8") if l.strip()]
    pal, partes, t = [], [], 0.0
    for i, fr in enumerate(frases):
        arq = os.path.join(pasta, f"_f{i:03d}.wav")
        bruto = arq + ".bruto.wav"; subprocess.run(["espeak-ng", "-v", "pt-br", "-s", str(vel), "-w", bruto, fr], check=True)
        # corta o silêncio das pontas e deixa 0,18 s de pausa (o QA reprova buraco de áudio > 0,4 s)
        corte = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,apad=pad_dur=0.18"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", bruto, "-af", corte, arq], check=True); os.remove(bruto)
        d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", arq]))
        ws = fr.split(); tot = sum(len(w) + 2 for w in ws); acc = t + .08; util = d - .16
        for w in ws:
            dd = util * (len(w) + 2) / tot; pal.append({"w": w, "start": round(acc, 3), "end": round(acc + dd, 3)}); acc += dd
        partes.append(arq); t += d
    lista = os.path.join(pasta, "_lista.txt"); open(lista, "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in partes))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lista, "-ar", "44100", os.path.join(pasta, "voz.wav")], check=True)
    for p in partes + [lista]: os.remove(p)
    json.dump(pal, open(os.path.join(pasta, "palavras.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"OK voz.wav {t:.1f}s, {len(pal)} palavras")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 165)
