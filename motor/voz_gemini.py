#!/usr/bin/env python3
"""Narracao dos Shorts do Fato Chocante com a voz Fenrir do Gemini TTS (aprovada em 18/12/2026) + tratamento de audio do motor.

Uso: python3 motor/voz_gemini.py roteiro.txt pasta_saida [--voz Fenrir] [--sem-pausas]
  roteiro.txt: o texto corrido da narracao (so o que e falado).
Saida em pasta_saida: voz.mp3 (ja sem silencio entre palavras), voz_palavras.json (tempos de cada palavra, ja deslocados),
  voz_original.mp3 (backup sem tratamento, nunca sobrescrito), voz_bruta.wav (resposta do Gemini).
Etapas: 1) Gemini TTS (voz e modelos em motor/voz_fato_chocante.json, troca de modelo se a cota acabar);
  2) tempos de palavra: faster-whisper se estiver instalado (caminho da nuvem: ver notas do projeto), senao estimativa
  por letras distribuida so pelos trechos com fala (silencio medido no audio);
  3) comprime cada silencio para no maximo 0,16 s direto no audio e comeca falando no quadro 1 (so depois estima os tempos); 4) o motor normaliza em -14 LUFS (mix_relativo) sozinho.
Chave: variavel de ambiente GEMINI_API_KEY (nunca gravar em arquivo)."""
import sys, os, json, base64, re, wave, subprocess, urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))

def tts(texto, cfg, voz):
    chave = os.environ["GEMINI_API_KEY"]; ultimo = ""
    corpo = {"contents": [{"parts": [{"text": cfg["estilo"] + texto}]}], "generationConfig": {"responseModalities": ["AUDIO"],
             "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voz}}}}}
    for m in cfg["modelos"]:
        req = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={chave}",
                                     json.dumps(corpo).encode(), {"Content-Type": "application/json"})
        try:
            r = json.load(urllib.request.urlopen(req, timeout=300)); p = r["candidates"][0]["content"]["parts"][0]["inlineData"]
            print("modelo:", m); return base64.b64decode(p["data"]), p.get("mimeType", "")
        except Exception as e:
            ultimo = f"{m}: {getattr(e, 'code', e)}"; print("falhou", ultimo, "- tentando o proximo modelo")
    sys.exit("sem modelo com cota: " + ultimo)

def gravar_wav(dados, mime, saida):
    if dados[:4] == b"RIFF": open(saida, "wb").write(dados); return
    w = wave.open(saida, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(dados); w.close()

def dur(arq): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", arq]))

def trechos_fala(arq):
    """trechos [(ini, fim)] com fala de verdade: tira o silencio (-38 dB, >= 0,12 s) das pontas e do meio."""
    d = dur(arq); sai = subprocess.run(["ffmpeg", "-hide_banner", "-i", arq, "-af", "silencedetect=n=-38dB:d=0.12", "-f", "null", "-"], capture_output=True, text=True).stderr
    sil, ini = [], None
    for l in sai.splitlines():
        m = re.search(r"silence_start: (-?[\d.]+)", l)
        if m: ini = max(0.0, float(m.group(1)))
        m = re.search(r"silence_end: ([\d.]+)", l)
        if m and ini is not None: sil.append((ini, float(m.group(1)))); ini = None
    if ini is not None: sil.append((ini, d))
    out, cur = [], 0.0
    for a_, b_ in sil:
        if a_ - cur > .05: out.append((cur, a_))
        cur = b_
    if d - cur > .05: out.append((cur, d))
    return out or [(0.0, d)]

def comprimir_silencios(entrada, saida, maxs=.16):
    """deixa cada silencio no maximo `maxs` s e comeca falando no quadro 1 (ZERO pausa > 0,25 s no padrao); corta direto no audio."""
    d = dur(entrada); tr = trechos_fala(entrada); h = maxs / 2; blocos = []
    for i, (a, b) in enumerate(tr):
        ini = max(0.0, a - (.02 if i == 0 else h)); fim = min(d, b + (.05 if i == len(tr) - 1 else h))
        if blocos and ini <= blocos[-1][1]: blocos[-1][1] = max(blocos[-1][1], fim)
        else: blocos.append([ini, fim])
    f = "".join(f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={max(0, b - a - .008):.3f}:d=0.008[k{i}];" for i, (a, b) in enumerate(blocos))
    f += "".join(f"[k{i}]" for i in range(len(blocos))) + f"concat=n={len(blocos)}:v=0:a=1[a]"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", entrada, "-filter_complex", f, "-map", "[a]", "-ar", "44100", "-b:a", "192k", saida], check=True)
    return d, dur(saida)

def palavras_whisper(arq, texto):
    try: from faster_whisper import WhisperModel
    except Exception: return None
    mod = os.environ.get("WHISPER_MODELO", "small")
    segs, _ = WhisperModel(mod, compute_type="int8").transcribe(arq, language="pt", word_timestamps=True)
    return [{"w": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3)} for s in segs for w in s.words]

def palavras_estimadas(texto, trechos):
    """estimativa apoiada na fala real: as palavras se distribuem so pelo tempo FALADO (por letras), pulando os silencios medidos."""
    ws = texto.split(); peso = [len(w) + 2 for w in ws]; tot = sum(peso); fala = sum(b - a for a, b in trechos); out, acc = [], 0.0
    def real(tf, fim=False):  # tempo de fala acumulado -> tempo real (inicio de palavra cai no trecho seguinte; fim fica no trecho atual)
        for a_, b_ in trechos:
            if tf < b_ - a_ - 1e-9 or (fim and tf <= b_ - a_ + 1e-9): return a_ + tf
            tf -= b_ - a_
        return trechos[-1][1]
    for w, pw in zip(ws, peso):
        dd = fala * pw / tot; out.append({"w": w, "start": round(real(acc), 3), "end": round(real(acc + dd, True), 3)}); acc += dd
    return out

def main(roteiro, pasta, voz=None, pausas=True):
    cfg = json.load(open(os.path.join(AQUI, "voz_fato_chocante.json"), encoding="utf-8")); voz = voz or cfg["voz"]
    os.makedirs(pasta, exist_ok=True); texto = " ".join(open(roteiro, encoding="utf-8").read().split())
    bruta = os.path.join(pasta, "voz_bruta.wav")
    if os.path.exists(bruta): sys.exit(f"{bruta} ja existe: apague ou use outra pasta (nao gasto cota duas vezes)")
    dados, mime = tts(texto, cfg, voz); gravar_wav(dados, mime, bruta)
    orig = os.path.join(pasta, "voz_original.mp3"); mp3 = os.path.join(pasta, "voz.mp3")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", bruta, "-ar", "44100", "-b:a", "192k", orig], check=True)  # backup sem tratamento
    if pausas: d0, d1 = comprimir_silencios(orig, mp3, cfg.get("pausa_max_s", .16)); print(f"silencios comprimidos: {d0:.2f}s -> {d1:.2f}s")
    else: subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", orig, "-c", "copy", mp3], check=True)
    pal = palavras_whisper(mp3, texto); fonte = "whisper"
    if not pal: pal = palavras_estimadas(texto, trechos_fala(mp3)); fonte = "estimativa por letras sobre a fala real"
    pj = os.path.join(pasta, "voz_palavras.json"); json.dump(pal, open(pj, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print(f"voz final {dur(mp3):.1f}s, {len(pal)} palavras (tempos: {fonte})")
    print("OK", mp3, pj)

if __name__ == "__main__":
    a = sys.argv[1:]; main(a[0], a[1], a[a.index("--voz") + 1] if "--voz" in a else None, "--sem-pausas" not in a)
