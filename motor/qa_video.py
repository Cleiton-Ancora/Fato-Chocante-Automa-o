#!/usr/bin/env python3
"""QA automatica do MP4 final (padrao da skill cartoon-audio-short): congelamento, quadro preto e loudness.
Uso: python3 motor/qa_video.py video.mp4 [--lufs -14] [--congelado 0.4]
Sai com codigo 1 se achar trecho congelado >= limite, quadro preto, pico acima de -1 dBTP ou loudness fora de +-1,5 LU."""
import re, subprocess, sys, argparse

def _ff(args):
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostats"] + args, capture_output=True, text=True).stderr

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("--lufs", type=float, default=-14.0); ap.add_argument("--congelado", type=float, default=0.4)
    a = ap.parse_args(); erros = []
    # 'noise' alto o bastante p/ ignorar ruido de compressao; duracao minima = limite
    f = _ff(["-i", a.video, "-vf", f"freezedetect=n=0.003:d={a.congelado}", "-an", "-f", "null", "-"])
    for ini, dur in zip(re.findall(r"freeze_start: ([\d.]+)", f), re.findall(r"freeze_duration: ([\d.]+)", f)):
        erros.append(f"congelado {float(dur):.2f}s a partir de {float(ini):.2f}s")
    b = _ff(["-i", a.video, "-vf", "blackdetect=d=0.04:pix_th=0.10", "-an", "-f", "null", "-"])
    for ini, dur in re.findall(r"black_start:([\d.]+) black_end:[\d.]+ black_duration:([\d.]+)", b):
        erros.append(f"quadro preto {float(dur):.2f}s a partir de {float(ini):.2f}s")
    l = _ff(["-i", a.video, "-af", "loudnorm=print_format=summary", "-vn", "-f", "null", "-"])
    mi = re.search(r"Input Integrated:\s+(-?[\d.]+)", l); mt = re.search(r"Input True Peak:\s+(-?[\d.]+)", l)
    if mi:
        i_, tp = float(mi.group(1)), float(mt.group(1)) if mt else 0.0
        print(f"loudness {i_:.1f} LUFS (alvo {a.lufs}), pico {tp:.1f} dBTP")
        if abs(i_ - a.lufs) > 1.5: erros.append(f"loudness {i_:.1f} LUFS fora de {a.lufs} +-1,5")
        if tp > -1.0: erros.append(f"pico {tp:.1f} dBTP acima de -1")
    print("QA OK" if not erros else "QA FALHOU:\n  " + "\n  ".join(erros)); sys.exit(1 if erros else 0)

if __name__ == "__main__": main()
