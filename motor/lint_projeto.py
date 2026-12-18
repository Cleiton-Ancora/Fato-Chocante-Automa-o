"""Checagem ANTES de renderizar (vertical e horizontal). Nao renderiza nada.
Uso: python3 lint_projeto.py projeto.json [--duracao SEG]
Avisa: angulo lateral vazio com ator, plano longo/curto demais, plano parado 4+ quadros sem camera/ator animado,
ator sem vida (quando 'vida' ligada e sem enfase), musica fora da regra, ausencia de trilha/virada, texto espelhado.
Saida: lista de 'ERRO' (corrigir) e 'AVISO' (conferir na folha de contato). Codigo de saida 1 se houver ERRO."""
import sys, json
FRACOS = {"quarto": ("direita", "esquerda"), "concessionaria": ("direita", "esquerda"), "agencia": ("direita", "esquerda"),
          "apto_novo": ("direita", "esquerda"), "sala_mae": ("direita",)}  # paredes vazias: usar 'frente' quando houver personagem

def checar(c, dur_total=None):
    if c.get("padrao") in ("v5", "v6"):  # expande como o motor faz
        c = dict(c, mix_relativo=c.get("mix_relativo", True), v4=True, v4_cfg=dict({"vida": True}, **c.get("v4_cfg", {})))
        if not c.get("musica"): c["trilha"] = c.get("trilha") or {"virada": c.get("virada")}
    er, av = [], []; sh = c.get("shots", [])
    for i, s in enumerate(sh):
        ini = s.get("inicio", 0); fim = s.get("fim") or (sh[i + 1].get("inicio") if i + 1 < len(sh) else dur_total)
        d = (fim - ini) if fim is not None else None; nome = s.get("id", f"#{i}")
        cen = s.get("cenario") or {}
        if s.get("atores") and cen.get("tipo") == "placa3d" and cen.get("angulo") in FRACOS.get(cen.get("nome"), ()):
            er.append(f"{nome}: angulo '{cen.get('angulo')}' em '{cen.get('nome')}' tem parede vazia com personagem -> usar 'frente'")
        if d is not None and d > 9: av.append(f"{nome}: plano de {d:.1f}s (muito longo; dividir ou animar camera)")
        if d is not None and 0 < d < .6: av.append(f"{nome}: plano de {d:.2f}s (curto demais para ler)")
        cam = s.get("camera") or {}
        parado = not (cam.get("para") or s.get("camera_viva", True)) and not s.get("atores") and not s.get("props")
        if d and d > .14 and parado: av.append(f"{nome}: nada se mexe (sem camera 'para', sem camera_viva, sem ator)")
        for a in s.get("atores", []):
            if (c.get("v4_cfg", {}).get("vida") or a.get("vida")) and d and d > 3 and not a.get("enfase") and not a.get("fala_em"):
                av.append(f"{nome}: ator sem 'enfase' num plano de {d:.1f}s (cabecada so em palavra enfatizada)")
        for t in (s.get("textos") or []):
            if isinstance(t, dict) and t.get("espelhar"): er.append(f"{nome}: texto espelhado")
    # gancho (regra V4 reconferida na analise de 44 Shorts, 18/12/2026): acao no quadro 1 e 3 planos nos 3 s
    if sh and c.get("v4"):
        n3 = sum(1 for s in sh if s.get("inicio", 0) < 3)
        p1 = sh[0]; d1 = (p1.get("fim") or (sh[1].get("inicio") if len(sh) > 1 else 0)) - p1.get("inicio", 0)
        if n3 < 3: av.append(f"gancho: {n3} plano(s) nos primeiros 3 s (meta V4: 3 planos, cortes a cada 1-2 s no inicio)")
        if d1 > 1.5: av.append(f"gancho: 1o plano de {d1:.1f}s (meta <= 1,2 s com a acao ja acontecendo)")
    if c.get("padrao") == "v6" and sh:  # ritmo medido na ficha de 44 Shorts: 24 planos em ~60 s, plano medio 2,5 s, estimulo novo a cada ~2,6 s
        ds = [((s_.get("fim") or (sh[i + 1].get("inicio") if i + 1 < len(sh) else dur_total or 0)) - s_.get("inicio", 0)) for i, s_ in enumerate(sh)]
        if ds and not (18 <= len(sh) <= 34): av.append(f"ritmo: {len(sh)} planos (ficha: mediana 24, faixa 15-35 em ~60 s)")
        if ds and not (2.0 <= sum(ds) / len(ds) <= 3.2): av.append(f"ritmo: plano medio {sum(ds) / len(ds):.1f}s (ficha: 2,5 s; faixa 2,0-3,2)")
        for i, d_ in enumerate(ds):
            if d_ > 4.5: av.append(f"{sh[i].get('id', '#' + str(i))}: plano de {d_:.1f}s (V6: estimulo novo a cada ~2,6 s; max 4,5 s)")
    m = c.get("musica"); mr = c.get("mix_relativo")
    if not mr: av.append("mix_relativo desligado: musica/SFX NAO seguem 50% da voz (padrao novo: \"mix_relativo\": true)")
    if mr and not (m or c.get("trilha")): av.append("mix_relativo ligado mas sem 'musica' nem 'trilha' (video sem trilha)")
    if mr and c.get("trilha") and not c["trilha"].get("virada"): av.append("trilha sem 'virada' (a musica nao para no desfecho)")
    if c.get("sem_audio") is None and not c.get("audio"): er.append("sem 'audio' no projeto")
    if c.get("v4") and not c.get("v4_cfg", {}).get("vida"): av.append("v4_cfg.vida desligado (personagens podem ficar estaticos)")
    return er, av

if __name__ == "__main__":
    c = json.load(open(sys.argv[1])); dt = float(sys.argv[sys.argv.index("--duracao") + 1]) if "--duracao" in sys.argv else c.get("duracao")
    er, av = checar(c, dt)
    for e in er: print("ERRO ", e)
    for a in av: print("AVISO", a)
    print(f"{len(er)} erro(s), {len(av)} aviso(s)"); sys.exit(1 if er else 0)
