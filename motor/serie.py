#!/usr/bin/env python3
"""Motor serie-sobrevivencia (04/12/2026): série de episódios numerados ("Dia 1 ao 100") em cima do fc-v4.
Camada por fora do motor: NÃO altera motor_cinematico.py nem motor_16x9.py.

1. Elenco fixo com aparência TRAVADA: o ator do plano diz só "personagem": "<nome>"; chapéu, cores, detalhe e seed
   vêm do elenco. Se o plano tentar mudar um campo da aparência, o render é recusado (o personagem nunca muda).
2. Cenário que evolui por dia: "evolucao" = faixas de dias com o cenário/hora/look padrão; plano com
   "cenario": {"do_dia": true, ...} herda o cenário do dia (o que o plano disser vence). "props_do_dia" somam
   objetos que ficam (ex.: abrigo construído no dia 5 aparece do dia 5 em diante).
3. Episódio numerado: abertura "DIA N" com o título (formato_episodio), selo "DIA N/TOTAL" no canto o vídeo todo
   e cartela final com o gancho do próximo dia. Tudo sobreposto no fim (ffmpeg), uma recodificação só.

Uso: python3 motor/serie.py episodio.json saida.mp4 [--partes N]   (16:9 usa motor_16x9.py e aceita --partes)
episodio.json = projeto.json do fc-v4 (9:16) ou do fc-v4-16x9 ("formato": "16:9") + bloco "serie":
{
  "serie": {"nome": "Sobrevivendo 100 dias", "formato_episodio": "Dia {n}: <acontecimento>", "episodio": 7, "total": 100,
            "acontecimento": "A primeira tempestade", "gancho": "Amanhã: a água acaba",
            "elenco": [{"nome": "Zé Palito", "papel": "protagonista",
                        "aparencia": {"chapeu": "bone", "cor_chapeu": [200, 40, 40], "roupa": [40, 62, 125], "detalhe": "cinto", "seed": 7}}],
            "evolucao": [{"dias": [1, 3], "cenario": {"tipo": "placa3d", "nome": "fazenda", "hora": "dia"}, "look": "dia"},
                         {"dias": [4, 100], "cenario": {"tipo": "placa3d", "nome": "mina"}, "look": "entardecer"}],
            "props_do_dia": [{"desde": 5, "prop": {"tipo": "objeto3d", "nome": "barril", "x": 850, "y": 1640, "largura": 300}}]},
  "shots": [{"cenario": {"do_dia": true, "angulo": "frente"}, "atores": [{"personagem": "Zé Palito", "ancora": "frente:0", "expr": "chocado"}], ...}]
}
"episodio" vem de molde.serie.proximo_episodio (estudio-canais); ao aprovar o vídeo: python producao/serie.py aprovar <canal>.
"""
import argparse, json, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
CAMPOS_APARENCIA = ("chapeu", "cor_chapeu", "roupa", "detalhe", "seed", "bigode", "cor_pele", "cabelo", "barba", "oculos")


def fonte(t):
    for p in ("/usr/share/fonts/truetype/google-fonts/Poppins-Black.ttf", "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if os.path.exists(p): return ImageFont.truetype(p, int(t))
    return ImageFont.load_default()


# ---------------- 1+2: expandir o episódio ----------------
def expandir(cfg):
    s = cfg["serie"]; n = int(s["episodio"]); elenco = {p["nome"]: p for p in s.get("elenco", [])}
    if not elenco: raise SystemExit("serie.elenco vazio: a série precisa do elenco com aparência travada")
    faixa = next((e for e in s.get("evolucao", []) if e["dias"][0] <= n <= e["dias"][1]), {})
    erros = []
    for i, sh in enumerate(cfg["shots"]):
        cen = sh.get("cenario", {})
        if cen.pop("do_dia", False):
            if not faixa: erros.append(f"plano {sh.get('id', i)}: cenario do_dia, mas nenhuma faixa de 'evolucao' cobre o dia {n}")
            sh["cenario"] = dict(faixa.get("cenario", {}), **cen)
            if faixa.get("look") and "look" not in sh: sh["look"] = faixa["look"]
            if sh["cenario"].get("tipo") == "placa3d":
                for pd in s.get("props_do_dia", []):
                    if n >= pd["desde"] and (not pd.get("angulo") or pd["angulo"] == sh["cenario"].get("angulo", "frente")):
                        sh.setdefault("props", []).append(dict(pd["prop"]))
        for a in sh.get("atores", []):
            nome = a.pop("personagem", None)
            if nome is None: continue
            if nome not in elenco: erros.append(f"plano {sh.get('id', i)}: personagem '{nome}' não está no elenco"); continue
            ap = elenco[nome]["aparencia"]
            for k in CAMPOS_APARENCIA:
                if k in a and k in ap and a[k] != ap[k]: erros.append(f"plano {sh.get('id', i)}: '{nome}' tentou mudar '{k}' (aparência travada)")
            a.update(ap); a["_personagem"] = nome
    if erros: raise SystemExit("RECUSADO:\n  " + "\n  ".join(erros))
    return cfg


# ---------------- 3: camada do episódio (abertura, selo, gancho) ----------------
def titulo_ep(s):
    n = int(s["episodio"]); t = s.get("formato_episodio", "Dia {n}: <acontecimento>").replace("{n}", str(n))
    return t.replace("<acontecimento>", s.get("acontecimento", "")).strip().rstrip(":")


def cartao(w, h, linhas, fundo=(10, 12, 20, 215)):
    """cartão central: lista de (texto, tamanho, cor)."""
    fs = [(t, fonte(sz), c) for t, sz, c in linhas]; larg = min(w - 80, max(int(f.getlength(t)) for t, f, _ in fs) + 120)
    alt = sum(int(f.size * 1.35) for _, f, _ in fs) + 80; im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im)
    x0, y0 = (w - larg) // 2, int(h * .36) - alt // 2
    d.rounded_rectangle((x0, y0, x0 + larg, y0 + alt), 36, fill=fundo); d.rectangle((x0, y0 + 30, x0 + 12, y0 + alt - 30), fill=(255, 200, 40, 255))
    y = y0 + 40
    for t, f, c in fs:
        while f.getlength(t) > larg - 80 and f.size > 20: f = fonte(f.size - 4)
        d.text((w / 2, y + f.size * .67), t, font=f, fill=c, anchor="mm", stroke_width=max(2, f.size // 18), stroke_fill=(10, 10, 14)); y += int(f.size * 1.35)
    return im


def selo(w, h, s):
    n, tot = int(s["episodio"]), s.get("total"); txt = f"DIA {n}" + (f"/{tot}" if tot else "")
    vert = h > w; f = fonte(46 if vert else 40); tw = int(f.getlength(txt)) + 56; th = f.size + 30
    im = Image.new("RGBA", (w, h)); d = ImageDraw.Draw(im)
    x, y = ((w - tw) // 2, 120) if vert else (w - tw - 50, 46)     # 9:16: dentro da área segura (abaixo do topo das redes)
    d.rounded_rectangle((x, y, x + tw, y + th), th // 2, fill=(12, 14, 22, 190), outline=(255, 200, 40, 255), width=4)
    d.text((x + tw / 2, y + th / 2), txt, font=f, fill=(255, 255, 255), anchor="mm")
    if tot:   # barra de progresso da série
        k = min(1, n / tot); d.rounded_rectangle((x + 18, y + th - 10, x + 18 + (tw - 36) * k, y + th - 5), 3, fill=(255, 200, 40, 255))
    return im


def sobrepor(video, saida, cfg, w, h):
    s = cfg["serie"]; tmp = tempfile.mkdtemp(prefix="serie_"); dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video]).decode())
    n = int(s["episodio"]); ab = s.get("dur_abertura", 2.4); gf = s.get("dur_gancho", 2.6)
    cartao(w, h, [(f"DIA {n}", 150 if h > w else 130, (255, 200, 40)), (s.get("acontecimento") or titulo_ep(s), 58 if h > w else 52, (255, 255, 255)),
                  (s.get("nome", ""), 34, (200, 205, 220))]).save(f"{tmp}/abertura.png")
    selo(w, h, s).save(f"{tmp}/selo.png")
    ins = ["-i", video, "-loop", "1", "-t", f"{dur:.3f}", "-i", f"{tmp}/selo.png", "-loop", "1", "-t", f"{ab:.3f}", "-i", f"{tmp}/abertura.png"]
    fil = (f"[2:v]format=rgba,fade=t=in:st=0:d=0.25:alpha=1,fade=t=out:st={ab - .35:.2f}:d=0.35:alpha=1[ab];"
           f"[1:v]format=rgba,fade=t=in:st={ab - .2:.2f}:d=0.3:alpha=1[se];[0:v][se]overlay=0:0[v1];[v1][ab]overlay=0:0:eof_action=pass[v2]")
    ult = "[v2]"
    if s.get("gancho"):
        cartao(w, h, [(s["gancho"], 64 if h > w else 56, (255, 255, 255)), (f"DIA {n + 1}", 44, (255, 200, 40))]).save(f"{tmp}/gancho.png")
        st = max(0, dur - gf); ins += ["-loop", "1", "-t", f"{gf:.3f}", "-i", f"{tmp}/gancho.png"]
        fil += f";[3:v]format=rgba,fade=t=in:st=0:d=0.3:alpha=1,setpts=PTS+{st:.3f}/TB[ga];[v2][ga]overlay=0:0:eof_action=pass[v3]"; ult = "[v3]"
    subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", fil, "-map", ult, "-map", "0:a?", "-c:v", "libx264", "-preset", "veryfast",
                    "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy", "-t", f"{dur:.3f}", saida], check=True)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("episodio"); ap.add_argument("saida"); ap.add_argument("--partes", type=int)
    ap.add_argument("--so-validar", action="store_true", help="só expande e confere o elenco/evolução (sem render)")
    a = ap.parse_args(); arq = os.path.abspath(a.episodio); saida = os.path.abspath(a.saida)
    cfg = expandir(json.load(open(arq, encoding="utf-8"))); s = cfg["serie"]
    largo = str(cfg.get("formato", "9:16")) in ("16:9", "16x9"); w, h = (1920, 1080) if largo else (1080, 1920)
    print(f"Episódio {s['episodio']}: {titulo_ep(s)} ({'16:9' if largo else '9:16'})")
    proj = os.path.join(os.path.dirname(arq), "_projeto_serie.json")
    json.dump({k: v for k, v in cfg.items() if k not in ("serie", "formato")}, open(proj, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if a.so_validar: print("OK", proj); return
    bruto = saida + ".bruto.mp4"
    cmd = [sys.executable, os.path.join(AQUI, "motor_16x9.py" if largo else "motor_cinematico.py"), proj, bruto]
    if largo and a.partes: cmd += ["--partes", str(a.partes)]
    subprocess.run(cmd, check=True)
    sobrepor(bruto, saida, cfg, w, h); os.remove(bruto)
    json.dump({"episodio": s["episodio"], "titulo": titulo_ep(s), "personagens": sorted({x.get("_personagem") for sh in cfg["shots"] for x in sh.get("atores", []) if x.get("_personagem")})},
              open(saida + ".episodio.json", "w", encoding="utf-8"), ensure_ascii=False)
    print("OK", saida)


if __name__ == "__main__":
    main()
