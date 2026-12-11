"""Trilha sonora procedural (so numpy, sem scipy). Serve para vertical e horizontal: so depende da duracao.
Uso:  python3 trilha.py saida.wav DURACAO [--bpm 100] [--clima misterio|tenso|leve|epico] [--virada SEG] [--seed N]
- Loop curto (bumbo/caixa, baixo, pad) ate 'virada'; na virada a musica PARA: golpe grave (sting) + drone baixo ate o fim.
- Sem 'virada' a musica roda ate o fim da duracao.
- Sintese deterministica (mesma seed = mesmo arquivo). O nivel absoluto nao importa: o mix_relativo.py ajusta a 50% da voz."""
import sys, wave, math, argparse
import numpy as np

SR = 44100
CLIMAS = {  # escala (semitons sobre a tonica), tonica em Hz, progressao (graus), brilho do pad
    "misterio": dict(escala=[0, 2, 3, 5, 7, 8, 10], raiz=55.0, prog=[0, 5, 3, 4], pad=.55, caixa=.5),
    "tenso":    dict(escala=[0, 1, 3, 5, 6, 8, 10], raiz=49.0, prog=[0, 1, 0, 5], pad=.45, caixa=.7),
    "leve":     dict(escala=[0, 2, 4, 5, 7, 9, 11], raiz=65.4, prog=[0, 4, 5, 3], pad=.7, caixa=.35),
    "epico":    dict(escala=[0, 2, 3, 5, 7, 8, 10], raiz=55.0, prog=[0, 3, 4, 0], pad=.9, caixa=.8),
}

def _env(n, a=.005, d=.2, sr=SR):
    t = np.arange(n) / sr
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / max(d, 1e-3))

def _bumbo(sr=SR):
    n = int(.28 * sr); t = np.arange(n) / sr; f = 110 * np.exp(-t * 18) + 42
    return np.sin(2 * np.pi * np.cumsum(f) / sr) * _env(n, .002, .09)

def _caixa(rng, sr=SR):
    n = int(.2 * sr); ru = rng.standard_normal(n); t = np.arange(n) / sr
    return (np.convolve(ru, [1, -.9], "same") * .35 + np.sin(2 * np.pi * 190 * t) * .3) * _env(n, .001, .06)

def _hat(rng, sr=SR):
    n = int(.05 * sr); return np.convolve(rng.standard_normal(n), [1, -1], "same") * _env(n, .001, .015) * .25

def _nota(f, dur, sr=SR, harm=(1, .5, .25), a=.01, d=None):
    n = int(dur * sr); t = np.arange(n) / sr; y = sum(h * np.sin(2 * np.pi * f * (i + 1) * t) for i, h in enumerate(harm))
    return y * _env(n, a, d or dur * .5)

def _soma(dst, src, i):
    if i >= len(dst): return
    j = min(len(dst), i + len(src)); dst[i:j] += src[:j - i]

def sting(sr=SR, dur=1.6):
    n = int(dur * sr); t = np.arange(n) / sr; f = 70 * np.exp(-t * 2.5) + 32
    return (np.sin(2 * np.pi * np.cumsum(f) / sr) * _env(n, .003, .6) * 1.0
            + np.sin(2 * np.pi * 220 * t) * np.exp(-t * 7) * .25)

def drone(dur, raiz, sr=SR):
    n = int(dur * sr); t = np.arange(n) / sr
    y = np.sin(2 * np.pi * raiz * t) * .6 + np.sin(2 * np.pi * raiz * 1.5 * t + .5) * .2 + np.sin(2 * np.pi * raiz * 2.003 * t) * .12
    y *= (.8 + .2 * np.sin(2 * np.pi * .18 * t))
    return y * np.minimum(1, t / .4)

def gerar(dur, bpm=100, clima="misterio", virada=None, seed=7, sr=SR):
    c = CLIMAS.get(clima, CLIMAS["misterio"]); rng = np.random.default_rng(seed)
    total = int(dur * sr); y = np.zeros(total); fim = int((virada if virada else dur) * sr); fim = min(fim, total)
    beat = 60.0 / bpm; compasso = 4 * beat; bumbo, caixa, hat = _bumbo(sr), _caixa(rng, sr), _hat(rng)
    nb = int(fim / (beat * sr)) + 2
    for b in range(nb):
        i = int(b * beat * sr)
        if i >= fim: break
        if b % 4 in (0, 2): _soma(y, bumbo * .9, i)
        if b % 4 in (1, 3): _soma(y, caixa * c["caixa"], i)
        _soma(y, hat, i); _soma(y, hat * .6, i + int(beat * sr / 2))
    esc, raiz = c["escala"], c["raiz"]
    for k in range(int(fim / (compasso * sr)) + 2):
        i0 = int(k * compasso * sr)
        if i0 >= fim: break
        gr = c["prog"][k % len(c["prog"])]; f0 = raiz * 2 ** (esc[gr % 7] / 12)
        for s in range(8):  # baixo em colcheias
            _soma(y, _nota(f0 * (2 if s % 4 == 3 else 1), beat * .45, sr, (1, .35), .005, beat * .3) * .55, i0 + int(s * beat / 2 * sr))
        for gi in (0, 2, 4):  # pad (acorde por tercas da escala)
            f = raiz * 4 * 2 ** (esc[(gr + gi) % 7] / 12); _soma(y, _nota(f, compasso, sr, (1, .3), .35, compasso * .8) * .12 * c["pad"], i0)
    m = np.abs(y[:fim]).max() or 1; y[:fim] /= m
    if virada and virada < dur:  # corta no fim da frase: rabicho curto, golpe grave e drone
        fade = int(.06 * sr); y[max(0, fim - fade):fim] *= np.linspace(1, 0, min(fade, fim))
        y[fim:] = 0; _soma(y, sting(sr) * 1.0, fim); _soma(y, drone(dur - virada, raiz, sr) * .45, fim)
    return y.astype(np.float32)

def salvar(y, caminho, sr=SR):
    pk = np.abs(y).max() or 1; pcm = (y / pk * .9 * 32767).astype("<i2")
    with wave.open(caminho, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("saida"); ap.add_argument("dur", type=float)
    ap.add_argument("--bpm", type=float, default=100); ap.add_argument("--clima", default="misterio", choices=list(CLIMAS))
    ap.add_argument("--virada", type=float, default=None); ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args(); salvar(gerar(a.dur, a.bpm, a.clima, a.virada, a.seed), a.saida); print("ok", a.saida)
