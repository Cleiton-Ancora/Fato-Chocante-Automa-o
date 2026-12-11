"""Mixagem por nivel RELATIVO a voz (vertical e horizontal; so depende do audio).
Regra: trilha = 50% do RMS (com gate) da voz (-6 dB); SFX <= 50% do RMS da voz e pico <= 0,7x o pico da voz.
Sem ducking e sem compressao: depois so ganho linear ate ~-14 LUFS + limitador de pico -1 dBFS.
Ativado no projeto com  "mix_relativo": true  (ou {"musica_rel":.5,"sfx_rel":.5,"lufs":-14,"pico_db":-1}).
Trilha: cfg["musica"] (arquivo) ou cfg["trilha"] = {"bpm":100,"clima":"misterio","virada":SEG}  (gerada por trilha.py)."""
import os, json, subprocess
import numpy as np
SR = 44100

def ler(arq):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", arq, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)

def rms_gate(y, janela=.05, gate_db=-45):
    n = int(janela * SR); k = len(y) // n
    if k == 0: return float(np.sqrt(np.mean(y ** 2)) or 1e-9)
    ms = (y[:k * n].reshape(k, n) ** 2).mean(axis=1); ativo = ms > 10 ** (gate_db / 10)
    return float(np.sqrt(ms[ativo].mean())) if ativo.any() else 1e-9

def db(x): return 20 * np.log10(max(x, 1e-12))

def mixar_relativo(cfg, video, audio, eventos, saida, SFX, duracao, trilha_mod=None):
    o = cfg["mix_relativo"] if isinstance(cfg["mix_relativo"], dict) else {}
    k_mu, k_sfx = o.get("musica_rel", .5), o.get("sfx_rel", .5); lufs = o.get("lufs", cfg.get("lufs", -14)); pico = o.get("pico_db", -1.0)
    dur = float(duracao(video)); N = int(dur * SR) + 1
    voz = np.zeros(N); v = ler(audio); voz[:min(N, len(v))] = v[:N]
    vr, vp = rms_gate(voz), float(np.abs(voz).max())
    mu = np.zeros(N); arq = cfg.get("musica")
    if cfg.get("trilha") and not (arq and os.path.exists(arq)):
        t = cfg["trilha"]; arq = saida + ".trilha.wav"
        trilha_mod.salvar(trilha_mod.gerar(dur, t.get("bpm", 100), t.get("clima", "misterio"), t.get("virada"), t.get("seed", 7)), arq)
    if arq and os.path.exists(arq):
        m = ler(arq)
        if len(m) < N: m = np.tile(m, N // len(m) + 1)
        mu = m[:N]; mu = mu * (vr * k_mu / rms_gate(mu))
    sf = np.zeros(N)
    for t_, nome in eventos:
        a = f"_sfx_{nome}.wav"
        if not os.path.exists(a): subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", SFX.get(nome, SFX["pop"]), a], check=True)
        s = ler(a); i = max(0, int(t_ * SR)); j = min(N, i + len(s))
        if j > i: sf[i:j] += s[:j - i]
    if np.abs(sf).max() > 0:
        g = min(vr * k_sfx / rms_gate(sf, gate_db=-60), .7 * vp / np.abs(sf).max()); sf *= g
    tot = voz + mu + sf
    tmp = saida + ".mix.wav"; pcm = np.clip(tot, -1, 1)
    import wave
    with wave.open(tmp, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((pcm * 32767).astype("<i2").tobytes())
    med = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", tmp, "-af", f"loudnorm=I={lufs}:TP={pico}:LRA=20:print_format=json",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    m = json.loads(med[med.rfind("{"):med.rfind("}") + 1]); ganho = lufs - float(m["input_i"])
    af = f"volume={ganho:.3f}dB,alimiter=limit={10 ** (pico / 20):.4f}:level=disabled,aresample=48000"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", video, "-i", tmp, "-filter_complex", f"[1:a]{af}[a]", "-map", "0:v", "-map", "[a]",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.3f}", saida], check=True)
    rel = dict(voz_rms_db=round(db(vr), 1), musica_rel_db=round(db(rms_gate(mu)) - db(vr), 1) if mu.any() else None,
               sfx_rel_db=round(db(rms_gate(sf, gate_db=-60)) - db(vr), 1) if sf.any() else None,
               sfx_pico_vs_voz=round(float(np.abs(sf).max() / vp), 2) if sf.any() else None, ganho_final_db=round(ganho, 1))
    print("mix_relativo:", json.dumps(rel)); os.remove(tmp)
    if arq and arq.endswith(".trilha.wav"): os.remove(arq)
    return rel
